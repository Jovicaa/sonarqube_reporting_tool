#!/usr/bin/env python3
"""
SonarQube Report Generator
Fetches scan results and generates HTML reports.
Supports both Overall and New Code period reporting.
"""

import requests
import argparse
import json
import sys
import yaml
from datetime import datetime
from jinja2 import Template
from pathlib import Path


class SonarQubeReporter:
    def __init__(self, config_path='config/config.yaml'):
        self.config = self.load_config(config_path)

        self.base_url = self._get_config_value('SONAR_URL', 'url')
        token = self._get_config_value('SONAR_TOKEN', 'token')

        self.session = requests.Session()
        self.session.auth = (token, '')

        self.sonar_version = self._get_sonar_version()

    def load_config(self, config_path):
        """Load configuration from YAML file"""
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)

    def _get_config_value(self, env_var, config_key):
        """Get value from environment variable first, fall back to config file."""
        import os
        env_value = os.environ.get(env_var)
        if env_value:
            return env_value
        return self.config['sonarqube'].get(config_key, '')

    def _get_sonar_version(self):
        """Detect SonarQube server version"""
        try:
            response = self.session.get(f"{self.base_url}/api/server/version")
            response.raise_for_status()
            version = response.text.strip()
            print(f"SonarQube version detected: {version}")
            return version
        except Exception as e:
            print(f"Warning: Could not detect SonarQube version: {e}")
            return "unknown"

    def _get_major_version(self):
        """Get major version number"""
        try:
            return int(self.sonar_version.split('.')[0])
        except (ValueError, IndexError):
            return 0

    def get_project_measures(self, project_key):
        """Fetch project measures from SonarQube"""
        endpoint = f"{self.base_url}/api/measures/component"
        params = {
            'component': project_key,
            'metricKeys': ','.join([
                'bugs', 'vulnerabilities', 'code_smells',
                'coverage', 'duplicated_lines_density',
                'security_hotspots', 'reliability_rating',
                'security_rating', 'sqale_rating',
                'ncloc',
                'new_bugs', 'new_vulnerabilities', 'new_code_smells',
                'new_coverage', 'new_duplicated_lines_density',
                'new_security_hotspots', 'new_reliability_rating',
                'new_security_rating', 'new_maintainability_rating',
                'new_lines'
            ])
        }

        response = self.session.get(endpoint, params=params)
        response.raise_for_status()
        return response.json()

    def get_project_issues(self, project_key, new_code_only=False):
        """Fetch project issues from SonarQube"""
        endpoint = f"{self.base_url}/api/issues/search"
        params = {
            'componentKeys': project_key,
            'resolved': 'false',
            'ps': 500
        }

        if new_code_only:
            major = self._get_major_version()
            if major >= 10:
                params['inNewCodePeriod'] = 'true'
                print("Using 'inNewCodePeriod' parameter (SonarQube 10+)")
            else:
                params['sinceLeakPeriod'] = 'true'
                print("Using 'sinceLeakPeriod' parameter (SonarQube < 10)")

        all_issues = []
        page = 1

        while True:
            params['p'] = page
            response = self.session.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()

            all_issues.extend(data['issues'])

            total = data['paging']['total']
            fetched = data['paging']['pageIndex'] * data['paging']['pageSize']
            if fetched >= total:
                break
            page += 1

        return all_issues

    def get_project_info(self, project_key):
        """Fetch basic project information"""
        endpoint = f"{self.base_url}/api/projects/search"
        params = {'q': project_key}

        response = self.session.get(endpoint, params=params)
        response.raise_for_status()
        data = response.json()

        for project in data['components']:
            if project['key'] == project_key:
                return project
        return None

    def get_new_code_period(self, project_key):
        """Fetch the new code period definition"""
        endpoint = f"{self.base_url}/api/new_code_periods/show"
        params = {'project': project_key}

        try:
            response = self.session.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()
            return {
                'type': data.get('type', 'Unknown'),
                'value': data.get('value', ''),
                'effective_value': data.get('effectiveValue', '')
            }
        except Exception:
            return {
                'type': 'Unknown',
                'value': '',
                'effective_value': ''
            }

    def get_last_analysis_date(self, project_key):
        """Get the date of the last analysis"""
        endpoint = f"{self.base_url}/api/project_analyses/search"
        params = {
            'project': project_key,
            'ps': 2
        }

        try:
            response = self.session.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()
            analyses = data.get('analyses', [])
            if len(analyses) >= 2:
                return analyses[1].get('date', '')
            elif len(analyses) == 1:
                return analyses[0].get('date', '')
            return ''
        except Exception:
            return ''

    def categorize_issues(self, issues):
        """Categorize issues by severity"""
        categories = {
            'BLOCKER': [],
            'CRITICAL': [],
            'MAJOR': [],
            'MINOR': [],
            'INFO': []
        }

        for issue in issues:
            severity = issue.get('severity', 'INFO')
            if severity in categories:
                categories[severity].append(issue)

        return categories

    def enrich_issues(self, issues):
        """Add display-friendly location info to each issue"""
        for issue in issues:
            # Build location string
            text_range = issue.get('textRange', {})
            start_line = text_range.get('startLine', issue.get('line', ''))
            end_line = text_range.get('endLine', '')
            start_offset = text_range.get('startOffset', '')
            end_offset = text_range.get('endOffset', '')

            # Format location display
            if start_line and end_line and start_line != end_line:
                issue['_location'] = f"L{start_line}-L{end_line}"
            elif start_line:
                issue['_location'] = f"L{start_line}"
            else:
                issue['_location'] = 'N/A'

            # Format column info
            if start_offset and end_offset:
                issue['_columns'] = f"Col {start_offset}-{end_offset}"
            elif start_offset:
                issue['_columns'] = f"Col {start_offset}"
            else:
                issue['_columns'] = ''

            # Build SonarQube direct link
            issue_key = issue.get('key', '')
            component = issue.get('component', '')
            if issue_key:
                issue['_sonar_link'] = (
                    f"{self.base_url}/project/issues"
                    f"?id={component.split(':')[0] if ':' in component else component}"
                    f"&open={issue_key}"
                )
            else:
                issue['_sonar_link'] = ''

            # Short file path
            if ':' in component:
                issue['_file_path'] = component.split(':')[-1]
            else:
                issue['_file_path'] = component

        return issues

    def calculate_metrics(self, measures_data, issues):
        """Calculate metrics from raw SonarQube data"""
        metrics = {}
        new_code_metrics = {}

        if 'component' in measures_data and 'measures' in measures_data['component']:
            for measure in measures_data['component']['measures']:
                metric_name = measure['metric']

                if metric_name.startswith('new_'):
                    period_data = measure.get('period', {})
                    if isinstance(period_data, dict):
                        new_code_metrics[metric_name] = period_data.get('value', '0')
                    else:
                        new_code_metrics[metric_name] = '0'
                else:
                    metrics[metric_name] = measure.get(
                        'value',
                        measure.get('period', {}).get('value', '0')
                    )

        severity_counts = {
            'BLOCKER': 0, 'CRITICAL': 0,
            'MAJOR': 0, 'MINOR': 0, 'INFO': 0
        }
        type_counts = {
            'BUG': 0, 'VULNERABILITY': 0, 'CODE_SMELL': 0
        }

        for issue in issues:
            severity = issue.get('severity')
            issue_type = issue.get('type')

            if severity in severity_counts:
                severity_counts[severity] += 1
            if issue_type in type_counts:
                type_counts[issue_type] += 1

        metrics['severity_counts'] = severity_counts
        metrics['type_counts'] = type_counts
        metrics['total_issues'] = sum(severity_counts.values())
        metrics['new_code'] = new_code_metrics

        return metrics

    def generate_html_report(self, project_info, metrics,
                              report_mode='both',
                              overall_issues=None,
                              new_code_issues=None,
                              new_code_period=None):
        """Generate HTML report using Jinja2 template"""
        template_path = Path('templates/report.html')
        with open(template_path, 'r') as f:
            template = Template(f.read())

        overall_issues = overall_issues or []
        new_code_issues = new_code_issues or []

        # Enrich issues with location data
        overall_issues = self.enrich_issues(overall_issues)
        new_code_issues = self.enrich_issues(new_code_issues)

        # Overall issue stats
        overall_severity_counts = {
            'BLOCKER': 0, 'CRITICAL': 0,
            'MAJOR': 0, 'MINOR': 0, 'INFO': 0
        }
        overall_type_counts = {
            'BUG': 0, 'VULNERABILITY': 0, 'CODE_SMELL': 0
        }
        for issue in overall_issues:
            sev = issue.get('severity')
            itype = issue.get('type')
            if sev in overall_severity_counts:
                overall_severity_counts[sev] += 1
            if itype in overall_type_counts:
                overall_type_counts[itype] += 1

        # New code issue stats
        new_code_severity_counts = {
            'BLOCKER': 0, 'CRITICAL': 0,
            'MAJOR': 0, 'MINOR': 0, 'INFO': 0
        }
        new_code_type_counts = {
            'BUG': 0, 'VULNERABILITY': 0, 'CODE_SMELL': 0
        }
        for issue in new_code_issues:
            sev = issue.get('severity')
            itype = issue.get('type')
            if sev in new_code_severity_counts:
                new_code_severity_counts[sev] += 1
            if itype in new_code_type_counts:
                new_code_type_counts[itype] += 1

        new_code_metrics = metrics.get('new_code', {})

        report_data = {
            'project_name': project_info.get('name', 'Unknown'),
            'project_key': project_info.get('key', 'Unknown'),
            'base_url': self.base_url,
            'last_analysis': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'report_mode': report_mode,

            # Overall
            'overall_issues': overall_issues,
            'overall_issue_categories': self.categorize_issues(overall_issues),
            'overall_total_issues': sum(overall_severity_counts.values()),
            'overall_severity_counts': overall_severity_counts,
            'overall_type_counts': overall_type_counts,
            'metrics': metrics,
            'summary': {
                'quality_gate_status': 'PASS' if float(metrics.get('reliability_rating', 5)) <= 3 else 'FAIL',
                'coverage': f"{metrics.get('coverage', '0')}%",
                'duplication': f"{metrics.get('duplicated_lines_density', '0')}%"
            },

            # New code
            'new_code_issues': new_code_issues,
            'new_code_issue_categories': self.categorize_issues(new_code_issues),
            'new_code_total_issues': sum(new_code_severity_counts.values()),
            'new_code_severity_counts': new_code_severity_counts,
            'new_code_type_counts': new_code_type_counts,
            'new_code_metrics': new_code_metrics,
            'new_code_period': new_code_period or {},
            'new_code_summary': {
                'coverage': f"{new_code_metrics.get('new_coverage', '0')}%",
                'duplication': f"{new_code_metrics.get('new_duplicated_lines_density', '0')}%",
                'new_lines': new_code_metrics.get('new_lines', '0')
            }
        }

        html_content = template.render(**report_data)

        output_dir = Path('reports')
        output_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        project_key_safe = project_info.get('key', 'unknown')
        filename = f"sonarqube_report_{project_key_safe}_{report_mode}_{timestamp}.html"
        output_path = output_dir / filename

        with open(output_path, 'w') as f:
            f.write(html_content)

        print(f"Report generated: {output_path}")
        return str(output_path)

    def run(self, project_key, report_mode='both'):
        """Main execution method"""
        print(f"Fetching data for project: {project_key}")
        print(f"Report mode: {report_mode}")

        project_info = self.get_project_info(project_key)
        if not project_info:
            print(f"ERROR: Project '{project_key}' not found on {self.base_url}")
            return None

        print(f"Project found: {project_info.get('name')}")

        measures_data = self.get_project_measures(project_key)
        print("Measures fetched.")

        metrics = self.calculate_metrics(measures_data, [])

        overall_issues = []
        new_code_issues = []
        new_code_period = None

        if report_mode in ['all', 'both']:
            overall_issues = self.get_project_issues(project_key, new_code_only=False)
            print(f"Overall issues fetched: {len(overall_issues)}")

        if report_mode in ['new_code', 'both']:
            new_code_issues = self.get_project_issues(project_key, new_code_only=True)
            new_code_period = self.get_new_code_period(project_key)
            print(f"New code issues fetched: {len(new_code_issues)}")
            print(f"New code period: {new_code_period.get('type')} - {new_code_period.get('value', '')}")

            if report_mode == 'both' and len(new_code_issues) == len(overall_issues) and len(overall_issues) > 0:
                print("")
                print("WARNING: New code issues count equals overall count!")
                print("Attempting fallback using createdAfter date...")

                last_date = self.get_last_analysis_date(project_key)
                if last_date:
                    print(f"  Previous analysis date: {last_date}")
                    new_code_issues = [
                        i for i in overall_issues
                        if i.get('creationDate', '') >= last_date
                    ]
                    print(f"  Filtered to {len(new_code_issues)} issues created after {last_date}")

            if report_mode == 'new_code':
                all_issues_check = self.get_project_issues(project_key, new_code_only=False)
                if len(new_code_issues) == len(all_issues_check) and len(all_issues_check) > 0:
                    print("")
                    print("WARNING: New code filter not working. Using date fallback...")
                    last_date = self.get_last_analysis_date(project_key)
                    if last_date:
                        print(f"  Previous analysis date: {last_date}")
                        new_code_issues = [
                            i for i in all_issues_check
                            if i.get('creationDate', '') >= last_date
                        ]
                        print(f"  Filtered to {len(new_code_issues)} issues after {last_date}")

        if overall_issues:
            metrics = self.calculate_metrics(measures_data, overall_issues)

        report_path = self.generate_html_report(
            project_info,
            metrics,
            report_mode=report_mode,
            overall_issues=overall_issues,
            new_code_issues=new_code_issues,
            new_code_period=new_code_period
        )

        # Save JSON
        json_data = {
            'project': project_info,
            'report_mode': report_mode,
            'overall_issue_count': len(overall_issues),
            'new_code_issue_count': len(new_code_issues),
            'new_code_period': new_code_period,
            'sonarqube_version': self.sonar_version,
            'generated_at': datetime.now().isoformat()
        }

        json_path = Path('reports') / f"data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(json_path, 'w') as f:
            json.dump(json_data, f, indent=2)

        print(f"JSON data saved: {json_path}")
        return report_path


def main():
    parser = argparse.ArgumentParser(description='SonarQube Report Generator')
    parser.add_argument('--project', required=True, help='SonarQube project key')
    parser.add_argument('--config', default='config/config.yaml', help='Config file path')
    parser.add_argument('--mode', choices=['all', 'new_code', 'both'],
                        default='both',
                        help='all=overall only, new_code=new code only, both=tabbed view (default)')

    args = parser.parse_args()

    reporter = SonarQubeReporter(args.config)
    report_path = reporter.run(args.project, report_mode=args.mode)

    if report_path:
        print(f"\nReport successfully generated: {report_path}")
        sys.exit(0)
    else:
        print("Failed to generate report")
        sys.exit(1)


if __name__ == "__main__":
    main()
