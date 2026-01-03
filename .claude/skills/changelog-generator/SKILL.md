# changelog-generator

Automatically creates user-facing changelogs from git commits by analyzing commit history, categorizing changes, and transforming technical commits into clear, customer-friendly release notes.

## Description

This skill transforms technical git commits into polished, user-friendly changelogs that your customers and users will actually understand. It analyzes commit history, intelligently categorizes changes, and converts developer language into accessible customer terminology.

## Primary Use Cases

- Generating release notes for new versions
- Creating weekly or monthly product update summaries
- Documenting changes for customer communication
- Preparing app store submission notes
- Producing update notifications for users
- Building internal release documentation
- Maintaining publicly-facing product changelogs

## Core Functionality

The skill performs five main operations:

1. **Git History Examination**: Analyzes commits from designated timeframes or version ranges
2. **Smart Categorization**: Organizes commits into logical groupings:
   - ✨ Features (new capabilities)
   - 🔧 Improvements (enhancements to existing features)
   - 🐛 Bug Fixes (problem resolutions)
   - 💥 Breaking Changes (backwards-incompatible changes)
   - 🔒 Security Updates (security-related fixes)
3. **Translation**: Converts developer language into accessible customer terminology
4. **Professional Formatting**: Produces clean, structured markdown entries
5. **Intelligent Filtering**: Removes non-user-facing commits (refactoring, tests, chores)

## Usage

Invoke this skill from your git repository root with natural language prompts:

**Basic Usage:**
```
/changelog-generator for the last 2 weeks
/changelog-generator from v1.0.0 to v1.1.0
/changelog-generator since 2024-01-01
/changelog-generator for December 2024
```

**Advanced Usage:**
```
/changelog-generator for v2.0.0 release with breaking changes highlighted
/changelog-generator last month in customer-friendly language
/changelog-generator since last release, excluding internal changes
```

## Output Format

The skill generates structured markdown in this format:

```markdown
## [Version] - YYYY-MM-DD

### ✨ New Features
- Clear, user-friendly description of new capability
- Another feature described in customer terms

### 🔧 Improvements
- Enhancement described with user benefit
- Performance improvement with tangible impact

### 🐛 Bug Fixes
- Problem resolution explained simply
- Another fix with user impact

### 💥 Breaking Changes
- Clear explanation of what changed and migration path

### 🔒 Security
- Security update (if applicable)
```

## Best Practices

1. **Execute from Repository Root**: Run the skill from the git repository root directory
2. **Specify Clear Ranges**: Use specific date ranges or version tags for targeted results
3. **Use Style Guide**: Create a `CHANGELOG_STYLE.md` file in your repo for consistency:
   ```markdown
   # Changelog Style Guide

   - Use customer-friendly language, avoid technical jargon
   - Focus on user benefits, not implementation details
   - Be concise but descriptive
   - Use active voice ("Added feature" not "Feature was added")
   - Include emoji prefixes for visual scanning
   ```
4. **Review Before Publishing**: Always review generated content before publishing
5. **Save to CHANGELOG.md**: Append or prepend to your CHANGELOG.md file

## Customization

The skill adapts to your project by:
- Reading existing CHANGELOG.md format and style
- Following CHANGELOG_STYLE.md guidelines if present
- Detecting conventional commit patterns
- Understanding your git tag naming conventions
- Recognizing your project's terminology and product names

## Examples

### Example 1: Release Notes
**User**: `/changelog-generator from v0.1.0 to v0.2.0`

**Output**:
```markdown
## [0.2.0] - 2025-12-23

### ✨ New Features
- **REST API**: Added complete RESTful API with OpenAPI documentation for easy integration
- **CLI Tool**: Introduced command-line interface for quick document management
- **Web UI**: Simple web interface for testing and demos

### 🔧 Improvements
- **Query Performance**: Improved retrieval speed to <2 seconds for 1000 chunks
- **Error Messages**: All errors now include specific codes and suggested fixes
- **Documentation**: Added 5-minute quickstart guide

### 🐛 Bug Fixes
- Fixed embedding dimension mismatch (now correctly uses 384 dimensions)
- Resolved MongoDB transaction rollback issues
- Corrected duplicate document detection logic

### 💥 Breaking Changes
- Changed default chunk size from 256 to 512 tokens (better context preservation)
- Modified QueryResult structure - added chunk_position and metadata fields
```

### Example 2: Weekly Summary
**User**: `/changelog-generator for the last week in customer-friendly language`

**Output**:
```markdown
## Updates - Week of Dec 16-23, 2025

### What's New
- You can now upload and search through Word documents (DOCX format)
- Added progress bars so you can see indexing status in real-time
- Health check endpoint shows system status at a glance

### Improvements
- Searches are now 30% faster thanks to optimized similarity calculations
- Better error messages tell you exactly what went wrong and how to fix it
- Duplicate documents are automatically detected, saving processing time

### Fixes
- Resolved issue where large PDFs would timeout during processing
- Fixed bug where queries with special characters would fail
- Corrected problem with concurrent document uploads
```

## Integration with Development Workflow

**Pre-Release Checklist:**
```bash
# 1. Generate changelog for new version
/changelog-generator from v1.0.0 to HEAD

# 2. Review and edit output
# 3. Save to CHANGELOG.md
# 4. Create git tag
git tag -a v1.1.0 -m "Release v1.1.0"

# 5. Push with tags
git push origin main --tags
```

## Technical Notes

- Works with any git repository
- Understands conventional commit formats (feat:, fix:, docs:, etc.)
- Respects .gitignore patterns
- Can parse merge commits and PR information
- Handles monorepo structures with path filtering

## Limitations

- Requires git repository with commit history
- Quality depends on commit message quality
- May need manual review for complex technical changes
- Cannot infer user benefits from poorly-written commits
- Best results with conventional commit conventions

## Tips for Better Results

1. **Write Good Commit Messages**: Use descriptive, user-focused commit messages
2. **Use Conventional Commits**: Format like `feat: add user dashboard` or `fix: resolve login timeout`
3. **Tag Releases**: Use semantic versioning tags (v1.0.0, v1.1.0)
4. **Maintain Style Guide**: Keep CHANGELOG_STYLE.md updated with terminology and preferences
5. **Regular Generation**: Generate changelogs frequently to catch issues early

## Related Skills

- **release-notes-generator**: Similar but focused on GitHub releases
- **commit-analyzer**: Analyzes commit patterns and suggests improvements
- **version-bumper**: Helps determine next version number based on changes
