
# Contributing Guidelines

Thank you for your interest in contributing to this project.

This document defines the development standards, contribution
workflow, coding conventions, quality requirements, and security
practices used throughout the project.

Our goal is to maintain reliable, secure, readable, testable,
and maintainable software.

---

## Table of Contents

- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Branching Strategy](#branching-strategy)
- [Commit Message Convention](#commit-message-convention)
- [Coding Standards](#coding-standards)
- [Software Design Principles](#software-design-principles)
- [Testing Requirements](#testing-requirements)
- [Pull Request Guidelines](#pull-request-guidelines)
- [Issue Management](#issue-management)
- [Documentation Standards](#documentation-standards)
- [Security and Data Privacy](#security-and-data-privacy)
- [Dependency Management](#dependency-management)
- [Definition of Done](#definition-of-done)
- [Release Management](#release-management)
- [Communication and Professional Conduct](#communication-and-professional-conduct)
- [License](#license)

---

## Getting Started

Before contributing:

1. Read the project README.md.
2. Review the project architecture and documentation.
3. Review existing issues and pull requests.
4. Install the required development tools.
5. Configure your local development environment.
6. Run the existing automated tests.

### Local Environment Setup

Follow the project-specific installation instructions
provided in README.md.

When applicable, copy `.env.example` to `.env` and
configure the required environment variables.

Never commit real credentials or sensitive information.

External contributors should fork the repository when
permitted. Repository collaborators may clone it directly.

---

## Development Workflow

This project follows a lightweight GitHub Flow strategy.

1. Identify a requirement, issue, or improvement.
2. Review the relevant acceptance criteria.
3. Create a branch from the latest main branch.
4. Implement the required changes.
5. Write or update automated tests.
6. Run quality and security checks.
7. Update the relevant documentation.
8. Commit changes using Conventional Commits.
9. Push the branch to GitHub.
10. Open a Pull Request.
11. Review and resolve feedback.
12. Merge changes after validation.
13. Delete the completed feature branch.

### Example Workflow

```bash
git switch main
git pull origin main

git switch -c feature/document-validation

# Implement changes and run tests.

git status
git diff

# Stage only the intended files.
git add src/ tests/

git diff --staged

git commit -m "feat(validation): add document validation"

git push -u origin feature/document-validation
```

Adapt the commands and paths to the actual project structure.

---

## Branching Strategy

The main branch represents the stable version of the project.

| Branch | Purpose |
| --- | --- |
| main | Stable and validated code |
| feature/* | New functionality |
| fix/* | Bug fixes |
| hotfix/* | Urgent production fixes |
| refactor/* | Internal code improvements |
| docs/* | Documentation updates |
| test/* | Automated testing |
| chore/* | Maintenance tasks |
| ci/* | Continuous integration changes |

### Branch Naming Examples

```text
feature/user-authentication
feature/excel-report-generation
fix/duplicate-record-validation
hotfix/authentication-error
refactor/database-access
docs/api-documentation
test/validation-rules
chore/update-dependencies
ci/configure-automated-tests
```

### Branch Rules

- Use descriptive names in English.
- Use lowercase letters and hyphens.
- Keep branches focused on a single objective.
- Avoid unrelated changes within the same branch.
- Synchronize with main when necessary.
- Delete branches after successful integration.
- Avoid direct commits to main during regular development.

---

## Commit Message Convention

This project follows
[Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).

### Commit Format

```text
type(scope): short description
```

The scope is optional but recommended when it provides
additional context.

### Commit Types

| Type | Description |
| --- | --- |
| feat | New functionality |
| fix | Bug correction |
| docs | Documentation changes |
| style | Formatting changes without behavior changes |
| refactor | Internal code restructuring |
| perf | Performance improvements |
| test | Automated testing changes |
| chore | Maintenance tasks |
| build | Build system or dependency changes |
| ci | Continuous integration changes |
| revert | Reversion of previous changes |

### Commit Examples

```text
feat(auth): implement user authentication
feat(reporting): add Excel export functionality
fix(validation): handle missing required fields
docs(readme): update installation instructions
refactor(database): simplify repository implementation
test(api): add integration tests
perf(processing): optimize batch operations
chore(deps): update project dependencies
ci(github): configure automated testing
```

### Commit Rules

- Write commit messages in English.
- Use clear and descriptive messages.
- Keep the subject concise.
- Use imperative verbs such as add, fix, update, or remove.
- Keep each commit focused on a logical change.
- Never include credentials or confidential information.

For breaking changes, use the Conventional Commits
breaking-change notation.

Example:

```text
feat(api)!: redesign authentication endpoints
```

Document migration requirements in the commit body
or associated release notes when necessary.

---

## Coding Standards

All source code should prioritize readability,
maintainability, reliability, and consistency.

### General Guidelines

- Use meaningful variable, function, and class names.
- Follow language-specific naming conventions.
- Keep functions focused on a clear responsibility.
- Avoid unnecessary code duplication.
- Avoid unexplained magic numbers.
- Validate external inputs.
- Handle exceptions appropriately.
- Remove unused code and imports.
- Document complex business logic.
- Avoid unnecessary architectural complexity.
- Keep configuration separate from application logic.

### Language-Specific Standards

| Language | Standard |
| --- | --- |
| Python | PEP 8 |
| JavaScript | ESLint and Prettier configuration |
| TypeScript | TypeScript conventions and ESLint |
| C# | Microsoft C# coding conventions |
| Java | Project-specific Java style guidelines |
| SQL | Consistent SQL formatting conventions |
| HTML/CSS | Semantic HTML and consistent formatting |

Use the formatter, linter, and configuration defined
by the specific project.

---

## Software Design Principles

Apply software engineering principles where appropriate
to the project's requirements and complexity.

### SOLID Principles

- Single Responsibility Principle.
- Open/Closed Principle.
- Liskov Substitution Principle.
- Interface Segregation Principle.
- Dependency Inversion Principle.

### Additional Principles

- DRY: Don't Repeat Yourself.
- KISS: Keep It Simple.
- YAGNI: You Aren't Gonna Need It.
- Separation of Concerns.
- High Cohesion and Low Coupling.
- Composition over Inheritance, when appropriate.

### Architecture Guidelines

- Separate business logic from infrastructure.
- Define clear component responsibilities.
- Avoid unnecessary dependencies between modules.
- Use abstractions when they provide measurable value.
- Document important architectural decisions.
- Select design patterns based on actual requirements.

---

## Testing Requirements

All significant changes should include appropriate
automated tests.

### Testing Strategy

Depending on the project, testing may include:

- Unit testing.
- Integration testing.
- Functional testing.
- Regression testing.
- End-to-end testing.
- Performance testing.
- Security testing.
- Boundary and edge case validation.

### Test Guidelines

- Test expected behavior.
- Test invalid inputs and error conditions.
- Test important boundary values.
- Keep tests independent and reproducible.
- Use synthetic test data.
- Avoid dependencies on production systems.
- Use mocks or test doubles when appropriate.
- Write regression tests for corrected defects.
- Do not disable failing tests to bypass validation.

### Testing Tools

| Technology | Recommended Tools |
| --- | --- |
| Python | Pytest, unittest |
| JavaScript | Jest, Vitest |
| C# / .NET | xUnit, NUnit, MSTest |
| Java | JUnit, Mockito |
| REST APIs | Postman, Newman |
| Web Applications | Playwright, Selenium |
| Performance | Locust, k6, JMeter |

### Code Coverage

Coverage targets should be defined according to
the project's risk, complexity, and requirements.

Prioritize meaningful tests for critical business logic
rather than increasing coverage percentages artificially.

---

## Pull Request Guidelines

Pull Requests should be clear, focused, and easy to review.

### Before Opening a Pull Request

- Ensure the implementation meets acceptance criteria.
- Run all relevant automated tests.
- Review your own code.
- Remove debugging statements.
- Check formatting and linting.
- Verify that no sensitive files are included.
- Update the relevant documentation.
- Update CHANGELOG.md for notable changes.

### Pull Request Description

Include:

- Summary of the changes.
- Reason for the changes.
- Related issue or requirement.
- Technical implementation details.
- Testing evidence.
- Screenshots when applicable.
- Known limitations.
- Breaking changes, if applicable.

### Review Requirements

- Resolve relevant review comments.
- Ensure required automated checks pass.
- Confirm that the changes meet acceptance criteria.
- Obtain approval when required by repository rules.
- Perform a documented self-review for solo projects.

Do not claim independent approval when only a
self-review has been performed.

---

## Issue Management

Use GitHub Issues to document bugs, enhancements,
technical tasks, and improvement opportunities.

### Recommended Issue Labels

| Label | Purpose |
| --- | --- |
| bug | Unexpected behavior |
| enhancement | New functionality or improvement |
| documentation | Documentation changes |
| testing | Testing-related tasks |
| security | Non-sensitive security-related tasks |
| performance | Performance improvements |
| refactoring | Internal code improvements |
| dependencies | Dependency maintenance |
| good first issue | Suitable for new contributors |
| help wanted | Assistance requested |
| priority: high | High-priority task |
| priority: medium | Medium-priority task |
| priority: low | Low-priority task |

### Bug Reports

Include the following information:

- Clear description of the problem.
- Steps to reproduce.
- Expected behavior.
- Actual behavior.
- Environment information.
- Relevant logs with sensitive information removed.
- Screenshots when applicable.

### Feature Requests

Include:

- Business problem or user need.
- Proposed functionality.
- Expected benefits.
- Acceptance criteria.
- Potential alternatives.
- Technical considerations.

Report sensitive security vulnerabilities privately
according to SECURITY.md.

---

## Documentation Standards

Documentation should remain consistent with the
current implementation.

### Required Documentation

Depending on the project, maintain:

- README.md.
- CHANGELOG.md.
- Installation instructions.
- Configuration instructions.
- Architecture documentation.
- API documentation.
- Testing instructions.
- Usage examples.
- Known limitations.

### Documentation Guidelines

- Write technical documentation in English.
- Use clear and professional language.
- Include reproducible examples.
- Keep screenshots up to date.
- Explain important design decisions.
- Document assumptions and limitations.
- Never report unverified performance metrics.
- Never present planned features as implemented.

---

## Security and Data Privacy

Security and privacy must be considered throughout
the software development lifecycle.

### Security Requirements

- Never commit passwords, API keys, or access tokens.
- Use environment variables or secure secret management.
- Apply the principle of least privilege.
- Validate and sanitize inputs where appropriate.
- Use parameterized database queries.
- Avoid exposing sensitive information in logs.
- Review third-party dependencies.
- Use secure communication protocols.
- Separate development and production environments.

### Data Privacy

- Use synthetic, public, or explicitly authorized datasets.
- Do not publish confidential business information.
- Do not include real customer or employee records.
- Do not publish proprietary employer source code.
- Remove sensitive metadata from shared files.
- Respect applicable licenses and privacy requirements.

For vulnerability reporting, refer to SECURITY.md.

---

## Dependency Management

- Add dependencies only when necessary.
- Use trusted and maintained packages.
- Document required runtime and dependency versions.
- Commit dependency lock files when appropriate.
- Review dependency updates before integration.
- Monitor known security vulnerabilities.
- Remove unused dependencies.
- Verify third-party license compatibility.

---

## Definition of Done

A task is considered complete when all applicable
requirements have been satisfied.

- [ ] Business requirements are fulfilled.
- [ ] Acceptance criteria are satisfied.
- [ ] Code follows project coding standards.
- [ ] Implementation has been reviewed.
- [ ] Relevant automated tests are implemented.
- [ ] Required tests pass successfully.
- [ ] Error conditions are handled appropriately.
- [ ] Security and privacy considerations are addressed.
- [ ] No credentials or confidential data are included.
- [ ] Dependencies are documented.
- [ ] Technical documentation is updated.
- [ ] Notable changes are recorded in CHANGELOG.md.
- [ ] Known limitations are documented.
- [ ] Required CI checks pass.
- [ ] Pull Request requirements are satisfied.

Mark non-applicable requirements as N/A and explain
the reason when necessary.

---

## Release Management

This project follows Semantic Versioning.

Before publishing a release:

1. Verify the release requirements.
2. Run the complete applicable test suite.
3. Review security and dependency considerations.
4. Update the application version.
5. Update CHANGELOG.md.
6. Verify installation and usage documentation.
7. Create the corresponding Git tag.
8. Publish the GitHub release.

Document known limitations and breaking changes
in the release notes.

---

## Communication and Professional Conduct

All contributors are expected to:

- Communicate respectfully and professionally.
- Provide constructive feedback.
- Respect different technical perspectives.
- Focus discussions on technical solutions.
- Report problems clearly and objectively.
- Respect intellectual property and confidentiality.
- Maintain an inclusive working environment.

---

## License

By contributing, you agree that your contributions
will be licensed under the project's applicable license.

Review the LICENSE file before submitting contributions.

Only submit code, documentation, and other materials
that you have the legal right to contribute.

---

## Maintainer

**Alejandro Espinoza Morales**

Software Developer | Process Automation | Data Analytics |
Cloud & IT Solutions

- GitHub: [alejandroespinoza-dev](https://github.com/alejandroespinoza-dev)
- LinkedIn: [Professional Profile](https://www.linkedin.com/in/alejandro-espinoza-morales-aaa408225/)

---

Thank you for contributing to reliable, secure,
and maintainable software.
