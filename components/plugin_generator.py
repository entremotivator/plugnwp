import os
import zipfile
import tempfile
from datetime import datetime
from jinja2 import Environment, FileSystemLoader
from .template_manager import TemplateManager

class PluginGenerator:
    def __init__(self, config):
        self.config = config
        self.template_manager = TemplateManager()
        self.plugin_slug = config['basic_info']['slug']
        self.plugin_name = config['basic_info']['name']
        
    def generate(self):
        """Generate the complete WordPress plugin"""
        # Create temporary directory for plugin files
        temp_dir = tempfile.mkdtemp()
        plugin_dir = os.path.join(temp_dir, self.plugin_slug)
        os.makedirs(plugin_dir)
        
        # Generate all plugin files
        self._generate_main_file(plugin_dir)
        self._generate_readme(plugin_dir)
        self._generate_uninstall(plugin_dir)
        
        # Generate feature-specific files
        if self.config['features']['rest_api']['enabled']:
            self._generate_rest_api(plugin_dir)
            
        if self.config['database']['enabled']:
            self._generate_database_files(plugin_dir)
            
        if self.config['features']['admin']['menu']:
            self._generate_admin_files(plugin_dir)
            
        if self.config['dashboard']['enabled']:
            self._generate_dashboard_files(plugin_dir)
            
        if self.config['shortcodes']['enabled']:
            self._generate_shortcode_files(plugin_dir)
            
        # Generate additional feature files
        self._generate_assets(plugin_dir)
        self._generate_includes(plugin_dir)
        
        # Create ZIP file
        zip_path = os.path.join(tempfile.gettempdir(), f"{self.plugin_slug}.zip")
        self._create_zip(plugin_dir, zip_path)
        
        return zip_path
    
    def _generate_main_file(self, plugin_dir):
        """Generate the main plugin file"""
        template = self.template_manager.get_template('main_plugin.php')
        content = template.render(config=self.config)
        
        with open(os.path.join(plugin_dir, f"{self.plugin_slug}.php"), 'w') as f:
            f.write(content)
    
    def _generate_readme(self, plugin_dir):
        """Generate readme.txt file"""
        template = self.template_manager.get_template('readme.txt')
        content = template.render(config=self.config)
        
        with open(os.path.join(plugin_dir, "readme.txt"), 'w') as f:
            f.write(content)
    
    def _generate_uninstall(self, plugin_dir):
        """Generate uninstall.php file"""
        template = self.template_manager.get_template('uninstall.php')
        content = template.render(config=self.config)
        
        with open(os.path.join(plugin_dir, "uninstall.php"), 'w') as f:
            f.write(content)
    
    def _generate_rest_api(self, plugin_dir):
        """Generate REST API files"""
        api_dir = os.path.join(plugin_dir, 'includes', 'api')
        os.makedirs(api_dir, exist_ok=True)
        
        # Main API class
        template = self.template_manager.get_template('api/rest-api.php')
        content = template.render(config=self.config)
        
        with open(os.path.join(api_dir, 'class-rest-api.php'), 'w') as f:
            f.write(content)
        
        # API endpoints
        endpoints_dir = os.path.join(api_dir, 'endpoints')
        os.makedirs(endpoints_dir, exist_ok=True)
        
        for endpoint in self.config['features']['rest_api']['endpoints']:
            endpoint_name = endpoint.split(' ')[1].replace('/', '-').replace('{', '').replace('}', '').strip('-')
            template = self.template_manager.get_template('api/endpoint.php')
            content = template.render(config=self.config, endpoint=endpoint, endpoint_name=endpoint_name)
            
            with open(os.path.join(endpoints_dir, f"class-{endpoint_name}-endpoint.php"), 'w') as f:
                f.write(content)
    
    def _generate_database_files(self, plugin_dir):
        """Generate database-related files"""
        db_dir = os.path.join(plugin_dir, 'includes', 'database')
        os.makedirs(db_dir, exist_ok=True)
        
        # Database manager
        template = self.template_manager.get_template('database/database-manager.php')
        content = template.render(config=self.config)
        
        with open(os.path.join(db_dir, 'class-database-manager.php'), 'w') as f:
            f.write(content)
        
        # Model classes for each table
        models_dir = os.path.join(db_dir, 'models')
        os.makedirs(models_dir, exist_ok=True)
        
        for table in self.config['database']['tables']:
            template = self.template_manager.get_template('database/model.php')
            content = template.render(config=self.config, table=table)
            
            with open(os.path.join(models_dir, f"class-{table['name']}-model.php"), 'w') as f:
                f.write(content)
    
    def _generate_admin_files(self, plugin_dir):
        """Generate admin interface files"""
        admin_dir = os.path.join(plugin_dir, 'admin')
        os.makedirs(admin_dir, exist_ok=True)
        
        # Admin class
        template = self.template_manager.get_template('admin/admin.php')
        content = template.render(config=self.config)
        
        with open(os.path.join(admin_dir, 'class-admin.php'), 'w') as f:
            f.write(content)
        
        # Admin pages
        pages_dir = os.path.join(admin_dir, 'pages')
        os.makedirs(pages_dir, exist_ok=True)
        
        # Main admin page
        template = self.template_manager.get_template('admin/pages/main-page.php')
        content = template.render(config=self.config)
        
        with open(os.path.join(pages_dir, 'main-page.php'), 'w') as f:
            f.write(content)
        
        # Settings page
        if self.config['features']['admin']['settings']:
            template = self.template_manager.get_template('admin/pages/settings-page.php')
            content = template.render(config=self.config)
            
            with open(os.path.join(pages_dir, 'settings-page.php'), 'w') as f:
                f.write(content)
    
    def _generate_dashboard_files(self, plugin_dir):
        """Generate dashboard files"""
        dashboard_dir = os.path.join(plugin_dir, 'admin', 'dashboard')
        os.makedirs(dashboard_dir, exist_ok=True)
        
        # Dashboard class
        template = self.template_manager.get_template('dashboard/dashboard.php')
        content = template.render(config=self.config)
        
        with open(os.path.join(dashboard_dir, 'class-dashboard.php'), 'w') as f:
            f.write(content)
        
        # Dashboard widgets
        widgets_dir = os.path.join(dashboard_dir, 'widgets')
        os.makedirs(widgets_dir, exist_ok=True)
        
        for component in self.config['dashboard']['components']:
            widget_name = component.lower().replace(' ', '-')
            template = self.template_manager.get_template('dashboard/widgets/widget.php')
            content = template.render(config=self.config, component=component, widget_name=widget_name)
            
            with open(os.path.join(widgets_dir, f"{widget_name}-widget.php"), 'w') as f:
                f.write(content)
    
    def _generate_shortcode_files(self, plugin_dir):
        """Generate shortcode files"""
        shortcodes_dir = os.path.join(plugin_dir, 'includes', 'shortcodes')
        os.makedirs(shortcodes_dir, exist_ok=True)
        
        # Shortcode manager
        template = self.template_manager.get_template('shortcodes/shortcode-manager.php')
        content = template.render(config=self.config)
        
        with open(os.path.join(shortcodes_dir, 'class-shortcode-manager.php'), 'w') as f:
            f.write(content)
        
        # Individual shortcode files
        for shortcode in self.config['shortcodes']['shortcodes']:
            template = self.template_manager.get_template('shortcodes/shortcode.php')
            content = template.render(config=self.config, shortcode=shortcode)
            
            with open(os.path.join(shortcodes_dir, f"class-{shortcode['name']}-shortcode.php"), 'w') as f:
                f.write(content)
    
    def _generate_assets(self, plugin_dir):
        """Generate CSS and JS assets"""
        assets_dir = os.path.join(plugin_dir, 'assets')
        css_dir = os.path.join(assets_dir, 'css')
        js_dir = os.path.join(assets_dir, 'js')
        
        os.makedirs(css_dir, exist_ok=True)
        os.makedirs(js_dir, exist_ok=True)
        
        # Admin CSS
        template = self.template_manager.get_template('assets/css/admin.css')
        content = template.render(config=self.config)
        
        with open(os.path.join(css_dir, 'admin.css'), 'w') as f:
            f.write(content)
        
        # Frontend CSS
        template = self.template_manager.get_template('assets/css/frontend.css')
        content = template.render(config=self.config)
        
        with open(os.path.join(css_dir, 'frontend.css'), 'w') as f:
            f.write(content)
        
        # Admin JS
        template = self.template_manager.get_template('assets/js/admin.js')
        content = template.render(config=self.config)
        
        with open(os.path.join(js_dir, 'admin.js'), 'w') as f:
            f.write(content)
        
        # Frontend JS
        template = self.template_manager.get_template('assets/js/frontend.js')
        content = template.render(config=self.config)
        
        with open(os.path.join(js_dir, 'frontend.js'), 'w') as f:
            f.write(content)
    
    def _generate_includes(self, plugin_dir):
        """Generate include files"""
        includes_dir = os.path.join(plugin_dir, 'includes')
        os.makedirs(includes_dir, exist_ok=True)
        
        # Core class
        template = self.template_manager.get_template('includes/core.php')
        content = template.render(config=self.config)
        
        with open(os.path.join(includes_dir, 'class-core.php'), 'w') as f:
            f.write(content)
        
        # Activator
        template = self.template_manager.get_template('includes/activator.php')
        content = template.render(config=self.config)
        
        with open(os.path.join(includes_dir, 'class-activator.php'), 'w') as f:
            f.write(content)
        
        # Deactivator
        template = self.template_manager.get_template('includes/deactivator.php')
        content = template.render(config=self.config)
        
        with open(os.path.join(includes_dir, 'class-deactivator.php'), 'w') as f:
            f.write(content)
    
    def _create_zip(self, plugin_dir, zip_path):
        """Create ZIP file from plugin directory"""
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(plugin_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, os.path.dirname(plugin_dir))
                    zipf.write(file_path, arcname)
    
    def get_structure_preview(self):
        """Get a preview of the plugin structure"""
        structure = f"""
{self.plugin_slug}/
├── {self.plugin_slug}.php (Main plugin file)
├── readme.txt (Plugin documentation)
├── uninstall.php (Cleanup on uninstall)
├── admin/
│   ├── class-admin.php (Admin interface)
│   ├── pages/
│   │   ├── main-page.php (Main admin page)
│   │   └── settings-page.php (Settings page)
"""
        
        if self.config['dashboard']['enabled']:
            structure += """│   └── dashboard/
│       ├── class-dashboard.php (Dashboard manager)
│       └── widgets/ (Dashboard widgets)
"""
        
        structure += """├── includes/
│   ├── class-core.php (Core functionality)
│   ├── class-activator.php (Plugin activation)
│   ├── class-deactivator.php (Plugin deactivation)
"""
        
        if self.config['features']['rest_api']['enabled']:
            structure += """│   ├── api/
│   │   ├── class-rest-api.php (REST API manager)
│   │   └── endpoints/ (API endpoints)
"""
        
        if self.config['database']['enabled']:
            structure += """│   ├── database/
│   │   ├── class-database-manager.php (Database manager)
│   │   └── models/ (Data models)
"""
        
        if self.config['shortcodes']['enabled']:
            structure += """│   └── shortcodes/
│       ├── class-shortcode-manager.php (Shortcode manager)
│       └── (Individual shortcode files)
"""
        
        structure += """└── assets/
    ├── css/
    │   ├── admin.css (Admin styles)
    │   └── frontend.css (Frontend styles)
    └── js/
        ├── admin.js (Admin scripts)
        └── frontend.js (Frontend scripts)
"""
        
        return structure

