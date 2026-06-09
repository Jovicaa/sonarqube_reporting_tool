# SonarQube Reporting Tool

A tool for generating clear, actionable reports from SonarQube analysis data.

This project is designed to help teams turn SonarQube results into readable reports that are easier to share with developers, team leads, managers, and stakeholders. It focuses on making code quality, issues, vulnerabilities, hotspots, and key project metrics more accessible outside the SonarQube UI.

## Features

- Connects to a SonarQube instance using its API.
- Collects project-level quality data and analysis results.
- Generates structured reports from SonarQube findings.
- Helps surface issues such as bugs, vulnerabilities, code smells, and security hotspots.
- Useful for internal reporting, audit support, delivery reviews, and quality tracking.

## Use Cases

This tool is useful when you need to:

- Share SonarQube results with non-technical stakeholders.
- Export analysis data into a more portable reporting format.
- Create recurring quality reports for teams or projects.
- Summarize issues and hotspots outside the SonarQube dashboard.
- Support compliance, release readiness, or quality gate review workflows.

## How It Works

The tool retrieves data from a SonarQube server through available API endpoints and transforms that data into a report-oriented format.

Depending on how the project is configured, the generated output may include:

- Project metadata
- Quality gate status
- Issue summaries
- Vulnerability summaries
- Security hotspots
- Severity breakdowns
- Rule or category grouping
- File-level or component-level findings
- Export-ready report artifacts

## Project Structure

```text
.
├── src/                  # Application source code
├── config/               # Configuration files, if applicable
├── output/               # Generated reports
├── tests/                # Test suite
├── requirements.txt      # Python dependencies (if Python)
├── package.json          # Node dependencies (if Node.js)
└── README.md
```

> Update this section to match the actual repository structure.

## Requirements

Before running the tool, make sure you have:

- Access to a running SonarQube instance
- A valid SonarQube token or authentication method
- Network access to the SonarQube server
- The required runtime installed for this project (for example Python or Node.js)

## Installation

Choose the setup instructions that match your stack and keep only the relevant one.

### Option 1: Python

```bash
git clone https://github.com/Jovicaa/sonarqube_reporting_tool.git
cd sonarqube_reporting_tool
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Option 2: Node.js

```bash
git clone https://github.com/Jovicaa/sonarqube_reporting_tool.git
cd sonarqube_reporting_tool
npm install
```

## Configuration

Most SonarQube reporting tools need the following configuration values:

- `SONARQUBE_URL` - Base URL of your SonarQube server
- `SONARQUBE_TOKEN` - Authentication token
- `SONARQUBE_PROJECT_KEY` - Target project key
- `OUTPUT_PATH` - Directory or file path for generated reports

Example `.env` file:

```env
SONARQUBE_URL=https://sonarqube.example.com
SONARQUBE_TOKEN=your_token_here
SONARQUBE_PROJECT_KEY=my_project_key
OUTPUT_PATH=./output
```

If this project uses a config file instead of environment variables, document that file here.

## Usage

Replace the examples below with the actual command used by this repository.

### Basic usage

```bash
python main.py
```

or

```bash
npm start
```

### Example with arguments

```bash
python main.py \
  --url https://sonarqube.example.com \
  --token your_token_here \
  --project my_project_key \
  --output ./output/report.html
```

### Example with environment variables

```bash
export SONARQUBE_URL=https://sonarqube.example.com
export SONARQUBE_TOKEN=your_token_here
export SONARQUBE_PROJECT_KEY=my_project_key

python main.py
```

## Example Output

Depending on the implementation, the tool may generate one or more of the following:

- HTML report
- JSON export
- CSV summary
- Markdown report
- PDF-ready data or rendered report assets

Example output directory:

```text
output/
├── report.html
├── report.json
└── summary.csv
```

## Report Contents

A generated report may include sections such as:

- Project overview
- Quality gate result
- Bugs by severity
- Vulnerabilities by severity
- Code smells summary
- Security hotspots
- New code issues
- Top affected files
- Rule/category distribution
- Actionable remediation overview

## Authentication

This tool should use a SonarQube token instead of hardcoded credentials whenever possible.

### Recommended approach

- Store secrets in environment variables.
- Do not commit tokens into the repository.
- Use a `.env` file locally and add it to `.gitignore`.
- Rotate tokens if they are ever exposed.

## Running Tests

If the project includes tests, document the correct command here.

### Python

```bash
pytest
```

### Node.js

```bash
npm test
```

## Development

For local development:

1. Clone the repository.
2. Install dependencies.
3. Configure your SonarQube connection.
4. Run the tool against a test project.
5. Verify generated report output.

Suggested improvements for contributors:

- Add more report formats
- Improve filtering and aggregation
- Add better CLI options
- Add support for multiple projects
- Improve charts and visual summaries
- Add automated tests for SonarQube API parsing

## CI/CD

This project can be integrated into CI/CD pipelines to generate reports automatically after analysis runs.

Typical workflow:

1. Run SonarQube scan
2. Wait for analysis completion
3. Execute this reporting tool
4. Publish or archive the generated report

This can be useful for:

- Pull request quality review
- Release validation
- Scheduled reporting
- Audit evidence collection

## Troubleshooting

### Authentication failed

- Verify the SonarQube token is valid.
- Confirm the token has permission to access the target project.
- Make sure the SonarQube URL is correct.

### Project not found

- Check the `projectKey` value.
- Confirm the project exists in SonarQube.
- Make sure the token has access to that project.

### Empty or incomplete report

- Confirm the project has completed analysis data.
- Check whether the relevant SonarQube API endpoints return results.
- Review filters, branch settings, or pagination logic.

### Connection issues

- Verify network access to the SonarQube instance.
- Check proxy, firewall, and SSL settings if applicable.

## Security Notes

- Never commit secrets, tokens, or internal server URLs unless intended.
- Prefer environment variables for all sensitive configuration.
- Review generated reports before sharing externally, especially if they include internal file paths, issue details, or project metadata.

## Roadmap

Potential future enhancements:

- Multi-project reporting
- Historical trend reporting
- Branch comparison
- Better dashboard-style output
- Export to PDF
- Email delivery
- Report scheduling
- Integration with CI tools

## Contributing

Contributions are welcome.

To contribute:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add or update tests
5. Submit a pull request

Please keep changes focused, documented, and consistent with the project structure.

## License

Add your license here.

This project is licensed under the GNU General Public License v3.0 (GPL-3.0). You may use, modify, and redistribute it for free, but any distributed derivative work must remain under the same license.

## Author

Created and (!)maintained by **Jovica Lekic**.

## Notes

This README is intentionally structured to cover the sections most developers expect in a repository:

- What the project does
- Why it exists
- How to install it
- How to configure it
- How to run it
- What it outputs
- How to contribute
- How to troubleshoot it

Before publishing, update the placeholders so the commands, file names, runtime, and output examples exactly match the implementation in this repository.
