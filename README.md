# Bulk Public File Uploader

A Python script for bulk uploading files from nested directories to a public upload API endpoint. This tool supports various file types and provides detailed upload statistics and error handling.

## Features

- **Multi-format Support**: Supports documents, images, videos, audio files, archives, code files, and more
- **Nested Directory Scanning**: Recursively scans directories and subdirectories
- **File Size Filtering**: Configurable maximum file size limit (default: 100MB)
- **Upload Statistics**: Detailed reporting of successful, failed, and skipped uploads
- **Error Handling**: Comprehensive error logging and retry mechanisms
- **Customizable Tags**: Add custom tags to uploaded files
- **File Type Filtering**: Filter uploads by specific file extensions
- **Rate Limiting**: Configurable delay between uploads to prevent API overload

## Supported File Types

### Documents
- PDF, DOC, DOCX, TXT, RTF, ODT
- Excel: XLS, XLSX
- PowerPoint: PPT, PPTX

### Images
- JPG, JPEG, PNG, GIF, BMP, SVG, WEBP, TIFF, ICO

### Videos
- MP4, AVI, MOV, WMV, FLV, WEBM, MKV, M4V

### Audio
- MP3, WAV, FLAC, AAC, OGG, WMA, M4A

### Archives
- ZIP, RAR, 7Z, TAR, GZ, BZ2

### Code Files
- PY, JS, HTML, CSS, JSON, XML, SQL, PHP, JAVA, CPP, C

### Other
- CSV, LOG, MD, YML, YAML, INI, CFG

## Installation

1. Clone or download this repository
2. Ensure you have Python 3.6+ installed
3. Install required dependencies:

```bash
pip install requests
```

## Usage

### Basic Usage

```bash
python app.py /path/to/your/directory
```

### Advanced Usage with Options

```bash
python app.py /path/to/directory --delay 1.0 --max-size 50 --filter "pdf,jpg,png" --tags "project1,important"
```

### Command Line Arguments

- `directory`: Path to the directory containing files to upload (required)
- `--delay`: Delay between uploads in seconds (default: 0.5)
- `--max-size`: Maximum file size in MB (default: 100)
- `--filter`: Comma-separated list of file extensions to upload (optional)
- `--tags`: Comma-separated list of custom tags to add to files (optional)

## Configuration

The script uses the following default API endpoint:
```
https://bonbackend.omadligrouphq.com/api/files/public-upload/
```

To use a different endpoint, modify the `api_url` parameter in the `BulkPublicUploader` class initialization.

## Output

The script provides detailed output including:

- Real-time upload progress
- File categorization (documents, images, videos, etc.)
- Upload success/failure status
- Comprehensive summary statistics
- List of failed uploads with error details
- List of skipped files with reasons

### Example Output

```
🚀 Bulk Public File Upload Started
📁 Scanning directory: /path/to/files
📊 Found 25 supported files to upload

📄 Uploading document: report.pdf... ✅ Success
🖼️  Uploading image: photo.jpg... ✅ Success
📹 Uploading video: presentation.mp4... ❌ Failed (File too large)

📈 Upload Summary:
Total files found: 25
Successful uploads: 23
Failed uploads: 1
Skipped files: 1
Success rate: 92.0%
Total time: 45.2 seconds
```

## Error Handling

The script handles various error scenarios:

- **Network errors**: Automatic retry with exponential backoff
- **File size limits**: Files exceeding the size limit are skipped
- **Unsupported formats**: Non-supported file types are automatically skipped
- **API errors**: Detailed error messages are logged and reported

## API Integration

The script integrates with a public upload API that expects:

- **Method**: POST
- **Content-Type**: multipart/form-data
- **Fields**:
  - `file`: The file to upload
  - `description`: File description (auto-generated)
  - `tags`: Comma-separated tags (optional)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source. Please check with the repository owner for specific licensing terms.

## Support

For issues, questions, or feature requests, please create an issue in the repository or contact the development team.

## Changelog

### Version 1.0.0
- Initial release
- Support for multiple file types
- Bulk upload functionality
- Comprehensive error handling
- Upload statistics and reporting