## ADDED Requirements

### Requirement: Markdown header-based chunking

The system SHALL split Markdown documents by header hierarchy (`#`, `##`, `###`) before applying character-based splitting for oversized sections.

#### Scenario: Markdown file with headers

- **WHEN** a `.md` file contains multiple header sections
- **THEN** the system splits by headers first, preserving header text in chunk metadata

#### Scenario: Oversized header section

- **WHEN** a header section exceeds `CHUNK_SIZE` after header splitting
- **THEN** the system applies RecursiveCharacterTextSplitter as a secondary split while retaining header metadata

### Requirement: Non-Markdown files use character splitting

The system SHALL continue using RecursiveCharacterTextSplitter for non-Markdown formats (TXT, PDF, DOCX).

#### Scenario: TXT file chunking unchanged

- **WHEN** a `.txt` file is ingested
- **THEN** the system splits using RecursiveCharacterTextSplitter with configured chunk_size and chunk_overlap
