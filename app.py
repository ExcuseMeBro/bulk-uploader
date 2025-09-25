#!/usr/bin/env python3
"""
Bulk Public File Upload Script
Bu script nested folderlardan turli xil tipdagi fayllarni public-upload API ga yuklaydi.
"""

import os
import requests
import json
import mimetypes
import time
from pathlib import Path
from typing import List, Dict
import argparse
from datetime import datetime

class BulkPublicUploader:
    def __init__(self, api_url: str = "https://bonbackend.omadligrouphq.com/api/files/public-upload/"):
        self.api_url = api_url
        self.supported_extensions = {
            # Hujjatlar
            'documents': ['.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt', '.xls', '.xlsx', '.ppt', '.pptx'],
            # Rasmlar
            'images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp', '.tiff', '.ico'],
            # Videolar
            'videos': ['.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mkv', '.m4v'],
            # Audio fayllar
            'audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a'],
            # Arxiv fayllar
            'archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2'],
            # Kod fayllari
            'code': ['.py', '.js', '.html', '.css', '.json', '.xml', '.sql', '.php', '.java', '.cpp', '.c'],
            # Boshqa
            'other': ['.csv', '.log', '.md', '.yml', '.yaml', '.ini', '.cfg']
        }
        
        self.upload_stats = {
            'total_files': 0,
            'successful_uploads': 0,
            'failed_uploads': 0,
            'skipped_files': 0,
            'start_time': None,
            'end_time': None
        }
        
        self.failed_files = []
        self.skipped_files = []

    def is_supported_file(self, file_path: str) -> bool:
        """Fayl qo'llab-quvvatlanadigan formatda ekanligini tekshiradi"""
        file_ext = Path(file_path).suffix.lower()
        
        for category, extensions in self.supported_extensions.items():
            if file_ext in extensions:
                return True
        return False

    def get_file_category(self, file_path: str) -> str:
        """Fayl kategoriyasini aniqlaydi"""
        file_ext = Path(file_path).suffix.lower()
        
        for category, extensions in self.supported_extensions.items():
            if file_ext in extensions:
                return category
        return 'unknown'

    def get_mime_type(self, file_path: str) -> str:
        """Fayl MIME tipini aniqlaydi"""
        mime_type, _ = mimetypes.guess_type(file_path)
        return mime_type or 'application/octet-stream'

    def scan_directory(self, directory: str, max_file_size: int = 100 * 1024 * 1024) -> List[str]:
        """Nested folderlarni skanlab, qo'llab-quvvatlanadigan fayllarni topadi"""
        supported_files = []
        
        print(f"📁 Scanning directory: {directory}")
        
        for root, dirs, files in os.walk(directory):
            # Hidden folderlarni o'tkazib yuborish
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            for file in files:
                # Hidden fayllarni o'tkazib yuborish
                if file.startswith('.'):
                    continue
                    
                file_path = os.path.join(root, file)
                
                # Fayl hajmini tekshirish
                try:
                    file_size = os.path.getsize(file_path)
                    if file_size > max_file_size:
                        print(f"⚠️  Skipping large file: {file_path} ({file_size / (1024*1024):.1f} MB)")
                        self.skipped_files.append({
                            'path': file_path,
                            'reason': f'File too large ({file_size / (1024*1024):.1f} MB)'
                        })
                        continue
                except OSError:
                    print(f"⚠️  Cannot access file: {file_path}")
                    continue
                
                # Fayl formatini tekshirish
                if self.is_supported_file(file_path):
                    supported_files.append(file_path)
                else:
                    self.skipped_files.append({
                        'path': file_path,
                        'reason': 'Unsupported file format'
                    })
        
        print(f"✅ Found {len(supported_files)} supported files")
        return supported_files

    def upload_file(self, file_path: str, custom_description: str = None, tags: List[str] = None) -> Dict:
        """Bitta faylni public API ga yuklaydi"""
        try:
            file_name = os.path.basename(file_path)
            file_category = self.get_file_category(file_path)
            mime_type = self.get_mime_type(file_path)
            
            # Tavsif yaratish
            if custom_description:
                description = custom_description
            else:
                relative_path = os.path.relpath(file_path)
                description = f"Bulk upload: {relative_path} (Category: {file_category})"
            
            # Teglar yaratish
            if tags is None:
                tags = ['bulk-upload', file_category, 'public']
            
            # Faylni yuklash
            with open(file_path, 'rb') as f:
                files = {
                    'file': (file_name, f, mime_type)
                }
                data = {
                    'description': description,
                    'tags': json.dumps(tags),
                    'is_public': 'true'
                }
                
                print(f"📤 Uploading: {file_name} ({file_category})")
                response = requests.post(self.api_url, files=files, data=data, timeout=60)
                
                if response.status_code == 201:
                    self.upload_stats['successful_uploads'] += 1
                    response_data = response.json()
                    file_id = response_data.get('file', {}).get('id', 'unknown')
                    print(f"✅ Success: {file_name} (ID: {file_id})")
                    return {
                        'success': True,
                        'file_id': file_id,
                        'response': response_data
                    }
                else:
                    self.upload_stats['failed_uploads'] += 1
                    error_msg = f"HTTP {response.status_code}: {response.text}"
                    print(f"❌ Failed: {file_name} - {error_msg}")
                    self.failed_files.append({
                        'path': file_path,
                        'error': error_msg
                    })
                    return {
                        'success': False,
                        'error': error_msg
                    }
                    
        except Exception as e:
            self.upload_stats['failed_uploads'] += 1
            error_msg = f"Exception: {str(e)}"
            print(f"❌ Error uploading {file_path}: {error_msg}")
            self.failed_files.append({
                'path': file_path,
                'error': error_msg
            })
            return {
                'success': False,
                'error': error_msg
            }

    def bulk_upload(self, directory: str, delay_seconds: float = 0.5, max_file_size: int = 100 * 1024 * 1024, 
                   file_filter: str = None, custom_tags: List[str] = None) -> Dict:
        """Bulk upload jarayonini boshqaradi"""
        
        print(f"🚀 Starting bulk upload from: {directory}")
        print(f"⏱️  Delay between uploads: {delay_seconds} seconds")
        print(f"📏 Max file size: {max_file_size / (1024*1024):.1f} MB")
        
        self.upload_stats['start_time'] = datetime.now()
        
        # Fayllarni skanlaش
        files_to_upload = self.scan_directory(directory, max_file_size)
        
        # Filter bo'yicha filtrlash
        if file_filter:
            files_to_upload = [f for f in files_to_upload if file_filter.lower() in f.lower()]
            print(f"🔍 Filtered to {len(files_to_upload)} files matching '{file_filter}'")
        
        self.upload_stats['total_files'] = len(files_to_upload)
        
        if not files_to_upload:
            print("⚠️  No files found to upload!")
            return self.upload_stats
        
        print(f"\n📊 Starting upload of {len(files_to_upload)} files...")
        print("=" * 50)
        
        # Har bir faylni yuklash
        for i, file_path in enumerate(files_to_upload, 1):
            print(f"\n[{i}/{len(files_to_upload)}]", end=" ")
            
            # Custom tags qo'shish
            tags = ['bulk-upload', self.get_file_category(file_path), 'public']
            if custom_tags:
                tags.extend(custom_tags)
            
            self.upload_file(file_path, tags=tags)
            
            # Delay
            if delay_seconds > 0 and i < len(files_to_upload):
                time.sleep(delay_seconds)
        
        self.upload_stats['end_time'] = datetime.now()
        self.upload_stats['skipped_files'] = len(self.skipped_files)
        
        return self.upload_stats

    def print_summary(self):
        """Upload natijalarini chop etadi"""
        print("\n" + "=" * 60)
        print("📊 BULK UPLOAD SUMMARY")
        print("=" * 60)
        
        stats = self.upload_stats
        print(f"📁 Total files found: {stats['total_files']}")
        print(f"✅ Successful uploads: {stats['successful_uploads']}")
        print(f"❌ Failed uploads: {stats['failed_uploads']}")
        print(f"⏭️  Skipped files: {stats['skipped_files']}")
        
        if stats['start_time'] and stats['end_time']:
            duration = stats['end_time'] - stats['start_time']
            print(f"⏱️  Total time: {duration}")
        
        # Muvaffaqiyat foizi
        if stats['total_files'] > 0:
            success_rate = (stats['successful_uploads'] / stats['total_files']) * 100
            print(f"📈 Success rate: {success_rate:.1f}%")
        
        # Xatoliklar ro'yxati
        if self.failed_files:
            print(f"\n❌ Failed files ({len(self.failed_files)}):")
            for failed in self.failed_files[:10]:  # Faqat birinchi 10 ta
                print(f"   • {failed['path']}: {failed['error']}")
            if len(self.failed_files) > 10:
                print(f"   ... and {len(self.failed_files) - 10} more")
        
        # O'tkazib yuborilgan fayllar
        if self.skipped_files:
            print(f"\n⏭️  Skipped files ({len(self.skipped_files)}):")
            for skipped in self.skipped_files[:5]:  # Faqat birinchi 5 ta
                print(f"   • {skipped['path']}: {skipped['reason']}")
            if len(self.skipped_files) > 5:
                print(f"   ... and {len(self.skipped_files) - 5} more")

def main():
    parser = argparse.ArgumentParser(description='Bulk Public File Upload Script')
    parser.add_argument('directory', help='Directory to scan for files')
    parser.add_argument('--api-url', default='http://localhost:8000/api/files/public-upload/', 
                       help='API endpoint URL')
    parser.add_argument('--delay', type=float, default=0.5, 
                       help='Delay between uploads in seconds')
    parser.add_argument('--max-size', type=int, default=100, 
                       help='Maximum file size in MB')
    parser.add_argument('--filter', type=str, 
                       help='Filter files by name/path containing this string')
    parser.add_argument('--tags', nargs='+', 
                       help='Additional tags to add to all files')
    
    args = parser.parse_args()
    
    # Directory mavjudligini tekshirish
    if not os.path.exists(args.directory):
        print(f"❌ Directory not found: {args.directory}")
        return
    
    # Uploader yaratish va ishga tushirish
    uploader = BulkPublicUploader(args.api_url)
    
    try:
        uploader.bulk_upload(
            directory=args.directory,
            delay_seconds=args.delay,
            max_file_size=args.max_size * 1024 * 1024,  # MB to bytes
            file_filter=args.filter,
            custom_tags=args.tags
        )
    except KeyboardInterrupt:
        print("\n\n⚠️  Upload interrupted by user!")
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
    finally:
        uploader.print_summary()

if __name__ == "__main__":
    main()