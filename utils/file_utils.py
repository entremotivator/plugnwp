import os
import shutil
import tempfile

def create_plugin_structure(plugin_slug, base_dir):
    """Create the basic plugin directory structure"""
    plugin_dir = os.path.join(base_dir, plugin_slug)
    
    # Create main directories
    directories = [
        plugin_dir,
        os.path.join(plugin_dir, 'admin'),
        os.path.join(plugin_dir, 'admin', 'pages'),
        os.path.join(plugin_dir, 'admin', 'dashboard'),
        os.path.join(plugin_dir, 'admin', 'dashboard', 'widgets'),
        os.path.join(plugin_dir, 'includes'),
        os.path.join(plugin_dir, 'includes', 'api'),
        os.path.join(plugin_dir, 'includes', 'api', 'endpoints'),
        os.path.join(plugin_dir, 'includes', 'database'),
        os.path.join(plugin_dir, 'includes', 'database', 'models'),
        os.path.join(plugin_dir, 'includes', 'shortcodes'),
        os.path.join(plugin_dir, 'assets'),
        os.path.join(plugin_dir, 'assets', 'css'),
        os.path.join(plugin_dir, 'assets', 'js'),
        os.path.join(plugin_dir, 'assets', 'images'),
        os.path.join(plugin_dir, 'languages'),
        os.path.join(plugin_dir, 'templates'),
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    return plugin_dir

def sanitize_filename(filename):
    """Sanitize filename for safe file operations"""
    # Remove or replace invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '-')
    
    # Remove multiple consecutive dashes
    while '--' in filename:
        filename = filename.replace('--', '-')
    
    # Remove leading/trailing dashes
    filename = filename.strip('-')
    
    return filename

def ensure_directory_exists(directory_path):
    """Ensure a directory exists, create if it doesn't"""
    if not os.path.exists(directory_path):
        os.makedirs(directory_path, exist_ok=True)
    return directory_path

def copy_file_with_backup(source, destination):
    """Copy file with backup if destination exists"""
    if os.path.exists(destination):
        backup_path = destination + '.backup'
        shutil.copy2(destination, backup_path)
    
    shutil.copy2(source, destination)
    return destination

def get_file_extension(filename):
    """Get file extension from filename"""
    return os.path.splitext(filename)[1].lower()

def is_valid_plugin_slug(slug):
    """Validate plugin slug format"""
    if not slug:
        return False
    
    # Check for valid characters (letters, numbers, hyphens, underscores)
    import re
    pattern = r'^[a-z0-9_-]+$'
    return bool(re.match(pattern, slug.lower()))

def create_temp_directory():
    """Create a temporary directory for plugin generation"""
    return tempfile.mkdtemp(prefix='wp_plugin_')

def cleanup_temp_directory(temp_dir):
    """Clean up temporary directory"""
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)

def get_file_size(file_path):
    """Get file size in bytes"""
    if os.path.exists(file_path):
        return os.path.getsize(file_path)
    return 0

def format_file_size(size_bytes):
    """Format file size in human readable format"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    import math
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    return f"{s} {size_names[i]}"

