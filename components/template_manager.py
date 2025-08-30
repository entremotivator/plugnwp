import os
from jinja2 import Environment, DictLoader
from datetime import datetime

class TemplateManager:
    def __init__(self):
        self.templates = self._load_templates()
        self.env = Environment(loader=DictLoader(self.templates))
        
        # Add custom filters
        self.env.filters['camelcase'] = self._camelcase
        self.env.filters['snakecase'] = self._snakecase
        self.env.filters['pascalcase'] = self._pascalcase
        self.env.filters['current_year'] = lambda x: datetime.now().year
    
    def get_template(self, template_name):
        """Get a template by name"""
        return self.env.get_template(template_name)
    
    def _camelcase(self, text):
        """Convert text to camelCase"""
        components = text.replace('-', '_').split('_')
        return components[0] + ''.join(x.title() for x in components[1:])
    
    def _snakecase(self, text):
        """Convert text to snake_case"""
        return text.replace('-', '_').lower()
    
    def _pascalcase(self, text):
        """Convert text to PascalCase"""
        return ''.join(x.title() for x in text.replace('-', '_').split('_'))
    
    def _load_templates(self):
        """Load all template definitions"""
        return {
            'main_plugin.php': '''<?php
/**
 * Plugin Name: {{ config.basic_info.name }}
 * Plugin URI: https://example.com/{{ config.basic_info.slug }}
 * Description: {{ config.basic_info.description }}
 * Version: {{ config.basic_info.version }}
 * Author: {{ config.basic_info.author_name }}
 * Author Email: {{ config.basic_info.author_email }}
 * Requires at least: {{ config.basic_info.wp_min_version }}
 * Requires PHP: {{ config.basic_info.php_min_version }}
 * Text Domain: {{ config.basic_info.slug }}
 * Domain Path: /languages
 * License: GPL v2 or later
 * License URI: https://www.gnu.org/licenses/gpl-2.0.html
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

// Define plugin constants
define('{{ config.basic_info.slug|upper }}_VERSION', '{{ config.basic_info.version }}');
define('{{ config.basic_info.slug|upper }}_PLUGIN_DIR', plugin_dir_path(__FILE__));
define('{{ config.basic_info.slug|upper }}_PLUGIN_URL', plugin_dir_url(__FILE__));
define('{{ config.basic_info.slug|upper }}_PLUGIN_FILE', __FILE__);

// Include the main plugin class
require_once {{ config.basic_info.slug|upper }}_PLUGIN_DIR . 'includes/class-core.php';

/**
 * Main plugin class
 */
class {{ config.basic_info.slug|pascalcase }} {
    
    /**
     * Plugin instance
     */
    private static $instance = null;
    
    /**
     * Get plugin instance
     */
    public static function get_instance() {
        if (null === self::$instance) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    /**
     * Constructor
     */
    private function __construct() {
        $this->init_hooks();
    }
    
    /**
     * Initialize hooks
     */
    private function init_hooks() {
        register_activation_hook(__FILE__, array($this, 'activate'));
        register_deactivation_hook(__FILE__, array($this, 'deactivate'));
        
        add_action('plugins_loaded', array($this, 'init'));
    }
    
    /**
     * Initialize plugin
     */
    public function init() {
        // Load text domain
        load_plugin_textdomain('{{ config.basic_info.slug }}', false, dirname(plugin_basename(__FILE__)) . '/languages');
        
        // Initialize core
        {{ config.basic_info.slug|pascalcase }}_Core::get_instance();
    }
    
    /**
     * Plugin activation
     */
    public function activate() {
        require_once {{ config.basic_info.slug|upper }}_PLUGIN_DIR . 'includes/class-activator.php';
        {{ config.basic_info.slug|pascalcase }}_Activator::activate();
    }
    
    /**
     * Plugin deactivation
     */
    public function deactivate() {
        require_once {{ config.basic_info.slug|upper }}_PLUGIN_DIR . 'includes/class-deactivator.php';
        {{ config.basic_info.slug|pascalcase }}_Deactivator::deactivate();
    }
}

// Initialize the plugin
{{ config.basic_info.slug|pascalcase }}::get_instance();
''',

            'readme.txt': '''=== {{ config.basic_info.name }} ===
Contributors: {{ config.basic_info.author_name|lower|replace(' ', '') }}
Tags: {{ config.basic_info.slug }}, wordpress, plugin
Requires at least: {{ config.basic_info.wp_min_version }}
Tested up to: 6.4
Requires PHP: {{ config.basic_info.php_min_version }}
Stable tag: {{ config.basic_info.version }}
License: GPLv2 or later
License URI: https://www.gnu.org/licenses/gpl-2.0.html

{{ config.basic_info.description }}

== Description ==

{{ config.basic_info.description }}

Features:
{% if config.features.rest_api.enabled %}
* REST API endpoints for data access
{% endif %}
{% if config.database.enabled %}
* Custom database tables for data storage
{% endif %}
{% if config.dashboard.enabled %}
* Admin dashboard with analytics
{% endif %}
{% if config.shortcodes.enabled %}
* Custom shortcodes for frontend display
{% endif %}
{% if config.features.admin.menu %}
* Admin interface for configuration
{% endif %}

== Installation ==

1. Upload the plugin files to the `/wp-content/plugins/{{ config.basic_info.slug }}` directory, or install the plugin through the WordPress plugins screen directly.
2. Activate the plugin through the 'Plugins' screen in WordPress
3. Use the Settings->{{ config.basic_info.name }} screen to configure the plugin

== Frequently Asked Questions ==

= How do I configure the plugin? =

After activation, go to the admin menu and look for "{{ config.basic_info.name }}" to access the configuration options.

== Screenshots ==

1. Admin dashboard
2. Settings page
3. Frontend display

== Changelog ==

= {{ config.basic_info.version }} =
* Initial release

== Upgrade Notice ==

= {{ config.basic_info.version }} =
Initial release of {{ config.basic_info.name }}.
''',

            'uninstall.php': '''<?php
/**
 * Uninstall script for {{ config.basic_info.name }}
 */

// If uninstall not called from WordPress, then exit
if (!defined('WP_UNINSTALL_PLUGIN')) {
    exit;
}

// Delete plugin options
delete_option('{{ config.basic_info.slug }}_settings');
delete_option('{{ config.basic_info.slug }}_version');

{% if config.database.enabled %}
// Drop custom tables
global $wpdb;

{% for table in config.database.tables %}
$wpdb->query("DROP TABLE IF EXISTS {$wpdb->prefix}{{ config.basic_info.slug }}_{{ table.name }}");
{% endfor %}
{% endif %}

// Clear any cached data
wp_cache_flush();
''',

            'includes/core.php': '''<?php
/**
 * Core plugin functionality
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class {{ config.basic_info.slug|pascalcase }}_Core {
    
    private static $instance = null;
    
    public static function get_instance() {
        if (null === self::$instance) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    private function __construct() {
        $this->init_hooks();
        $this->load_dependencies();
    }
    
    private function init_hooks() {
        add_action('init', array($this, 'init'));
        add_action('wp_enqueue_scripts', array($this, 'enqueue_frontend_scripts'));
        add_action('admin_enqueue_scripts', array($this, 'enqueue_admin_scripts'));
    }
    
    private function load_dependencies() {
        {% if config.features.admin.menu %}
        require_once {{ config.basic_info.slug|upper }}_PLUGIN_DIR . 'admin/class-admin.php';
        {% endif %}
        
        {% if config.features.rest_api.enabled %}
        require_once {{ config.basic_info.slug|upper }}_PLUGIN_DIR . 'includes/api/class-rest-api.php';
        {% endif %}
        
        {% if config.database.enabled %}
        require_once {{ config.basic_info.slug|upper }}_PLUGIN_DIR . 'includes/database/class-database-manager.php';
        {% endif %}
        
        {% if config.shortcodes.enabled %}
        require_once {{ config.basic_info.slug|upper }}_PLUGIN_DIR . 'includes/shortcodes/class-shortcode-manager.php';
        {% endif %}
        
        {% if config.dashboard.enabled %}
        require_once {{ config.basic_info.slug|upper }}_PLUGIN_DIR . 'admin/dashboard/class-dashboard.php';
        {% endif %}
    }
    
    public function init() {
        {% if config.features.admin.menu %}
        {{ config.basic_info.slug|pascalcase }}_Admin::get_instance();
        {% endif %}
        
        {% if config.features.rest_api.enabled %}
        {{ config.basic_info.slug|pascalcase }}_REST_API::get_instance();
        {% endif %}
        
        {% if config.database.enabled %}
        {{ config.basic_info.slug|pascalcase }}_Database_Manager::get_instance();
        {% endif %}
        
        {% if config.shortcodes.enabled %}
        {{ config.basic_info.slug|pascalcase }}_Shortcode_Manager::get_instance();
        {% endif %}
        
        {% if config.dashboard.enabled %}
        {{ config.basic_info.slug|pascalcase }}_Dashboard::get_instance();
        {% endif %}
    }
    
    public function enqueue_frontend_scripts() {
        wp_enqueue_style(
            '{{ config.basic_info.slug }}-frontend',
            {{ config.basic_info.slug|upper }}_PLUGIN_URL . 'assets/css/frontend.css',
            array(),
            {{ config.basic_info.slug|upper }}_VERSION
        );
        
        wp_enqueue_script(
            '{{ config.basic_info.slug }}-frontend',
            {{ config.basic_info.slug|upper }}_PLUGIN_URL . 'assets/js/frontend.js',
            array('jquery'),
            {{ config.basic_info.slug|upper }}_VERSION,
            true
        );
    }
    
    public function enqueue_admin_scripts($hook) {
        wp_enqueue_style(
            '{{ config.basic_info.slug }}-admin',
            {{ config.basic_info.slug|upper }}_PLUGIN_URL . 'assets/css/admin.css',
            array(),
            {{ config.basic_info.slug|upper }}_VERSION
        );
        
        wp_enqueue_script(
            '{{ config.basic_info.slug }}-admin',
            {{ config.basic_info.slug|upper }}_PLUGIN_URL . 'assets/js/admin.js',
            array('jquery'),
            {{ config.basic_info.slug|upper }}_VERSION,
            true
        );
        
        wp_localize_script('{{ config.basic_info.slug }}-admin', '{{ config.basic_info.slug|camelcase }}Ajax', array(
            'ajaxurl' => admin_url('admin-ajax.php'),
            'nonce' => wp_create_nonce('{{ config.basic_info.slug }}_nonce')
        ));
    }
}
''',

            'includes/activator.php': '''<?php
/**
 * Plugin activation functionality
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class {{ config.basic_info.slug|pascalcase }}_Activator {
    
    public static function activate() {
        // Set plugin version
        update_option('{{ config.basic_info.slug }}_version', {{ config.basic_info.slug|upper }}_VERSION);
        
        {% if config.database.enabled %}
        // Create database tables
        self::create_tables();
        {% endif %}
        
        // Set default options
        self::set_default_options();
        
        // Flush rewrite rules
        flush_rewrite_rules();
    }
    
    {% if config.database.enabled %}
    private static function create_tables() {
        global $wpdb;
        
        require_once(ABSPATH . 'wp-admin/includes/upgrade.php');
        
        {% for table in config.database.tables %}
        // Create {{ table.name }} table
        $table_name = $wpdb->prefix . '{{ config.basic_info.slug }}_{{ table.name }}';
        
        $charset_collate = $wpdb->get_charset_collate();
        
        $sql = "CREATE TABLE $table_name (
            id bigint(20) NOT NULL AUTO_INCREMENT,
            {% for column in table.columns %}
            {{ column.name }} {{ column.type }}{% if column.length %}({{ column.length }}){% endif %}{% if not column.null %} NOT NULL{% endif %},
            {% endfor %}
            created_at datetime DEFAULT CURRENT_TIMESTAMP,
            updated_at datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (id)
        ) $charset_collate;";
        
        dbDelta($sql);
        {% endfor %}
    }
    {% endif %}
    
    private static function set_default_options() {
        $default_settings = array(
            'version' => {{ config.basic_info.slug|upper }}_VERSION,
            {% if config.features.rest_api.enabled %}
            'api_enabled' => true,
            {% endif %}
            {% if config.dashboard.enabled %}
            'dashboard_enabled' => true,
            {% endif %}
            'initialized' => true
        );
        
        add_option('{{ config.basic_info.slug }}_settings', $default_settings);
    }
}
''',

            'includes/deactivator.php': '''<?php
/**
 * Plugin deactivation functionality
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class {{ config.basic_info.slug|pascalcase }}_Deactivator {
    
    public static function deactivate() {
        // Clear scheduled events
        wp_clear_scheduled_hook('{{ config.basic_info.slug }}_cron_hook');
        
        // Flush rewrite rules
        flush_rewrite_rules();
        
        // Clear any cached data
        wp_cache_flush();
    }
}
''',

            'admin/admin.php': '''<?php
/**
 * Admin functionality
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class {{ config.basic_info.slug|pascalcase }}_Admin {
    
    private static $instance = null;
    
    public static function get_instance() {
        if (null === self::$instance) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    private function __construct() {
        add_action('admin_menu', array($this, 'add_admin_menu'));
        add_action('admin_init', array($this, 'admin_init'));
    }
    
    public function add_admin_menu() {
        add_menu_page(
            '{{ config.basic_info.name }}',
            '{{ config.basic_info.name }}',
            'manage_options',
            '{{ config.basic_info.slug }}',
            array($this, 'admin_page'),
            'dashicons-admin-plugins',
            30
        );
        
        {% if config.features.admin.settings %}
        add_submenu_page(
            '{{ config.basic_info.slug }}',
            'Settings',
            'Settings',
            'manage_options',
            '{{ config.basic_info.slug }}-settings',
            array($this, 'settings_page')
        );
        {% endif %}
        
        {% if config.dashboard.enabled %}
        add_submenu_page(
            '{{ config.basic_info.slug }}',
            'Dashboard',
            'Dashboard',
            'manage_options',
            '{{ config.basic_info.slug }}-dashboard',
            array($this, 'dashboard_page')
        );
        {% endif %}
    }
    
    public function admin_init() {
        register_setting('{{ config.basic_info.slug }}_settings', '{{ config.basic_info.slug }}_settings');
    }
    
    public function admin_page() {
        include {{ config.basic_info.slug|upper }}_PLUGIN_DIR . 'admin/pages/main-page.php';
    }
    
    {% if config.features.admin.settings %}
    public function settings_page() {
        include {{ config.basic_info.slug|upper }}_PLUGIN_DIR . 'admin/pages/settings-page.php';
    }
    {% endif %}
    
    {% if config.dashboard.enabled %}
    public function dashboard_page() {
        include {{ config.basic_info.slug|upper }}_PLUGIN_DIR . 'admin/dashboard/class-dashboard.php';
        {{ config.basic_info.slug|pascalcase }}_Dashboard::render();
    }
    {% endif %}
}
''',

            'admin/pages/main-page.php': '''<div class="wrap">
    <h1><?php echo esc_html(get_admin_page_title()); ?></h1>
    
    <div class="notice notice-info">
        <p><?php _e('Welcome to {{ config.basic_info.name }}! Configure your settings below.', '{{ config.basic_info.slug }}'); ?></p>
    </div>
    
    <div class="card">
        <h2><?php _e('Plugin Information', '{{ config.basic_info.slug }}'); ?></h2>
        <table class="form-table">
            <tr>
                <th scope="row"><?php _e('Version', '{{ config.basic_info.slug }}'); ?></th>
                <td><?php echo esc_html({{ config.basic_info.slug|upper }}_VERSION); ?></td>
            </tr>
            <tr>
                <th scope="row"><?php _e('Author', '{{ config.basic_info.slug }}'); ?></th>
                <td><?php echo esc_html('{{ config.basic_info.author_name }}'); ?></td>
            </tr>
            {% if config.features.rest_api.enabled %}
            <tr>
                <th scope="row"><?php _e('REST API', '{{ config.basic_info.slug }}'); ?></th>
                <td><span class="dashicons dashicons-yes-alt" style="color: green;"></span> <?php _e('Enabled', '{{ config.basic_info.slug }}'); ?></td>
            </tr>
            {% endif %}
            {% if config.database.enabled %}
            <tr>
                <th scope="row"><?php _e('Database Tables', '{{ config.basic_info.slug }}'); ?></th>
                <td><?php echo esc_html('{{ config.database.tables|length }} tables created'); ?></td>
            </tr>
            {% endif %}
        </table>
    </div>
    
    {% if config.shortcodes.enabled %}
    <div class="card">
        <h2><?php _e('Available Shortcodes', '{{ config.basic_info.slug }}'); ?></h2>
        <table class="wp-list-table widefat fixed striped">
            <thead>
                <tr>
                    <th><?php _e('Shortcode', '{{ config.basic_info.slug }}'); ?></th>
                    <th><?php _e('Description', '{{ config.basic_info.slug }}'); ?></th>
                    <th><?php _e('Usage', '{{ config.basic_info.slug }}'); ?></th>
                </tr>
            </thead>
            <tbody>
                {% for shortcode in config.shortcodes.shortcodes %}
                <tr>
                    <td><code>[{{ shortcode.name }}]</code></td>
                    <td><?php echo esc_html('{{ shortcode.description }}'); ?></td>
                    <td><code>[{{ shortcode.name }}{% for attr in shortcode.attributes %} {{ attr.name }}="{{ attr.default }}"{% endfor %}]</code></td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
    {% endif %}
</div>
''',

            'admin/pages/settings-page.php': '''<div class="wrap">
    <h1><?php echo esc_html(get_admin_page_title()); ?></h1>
    
    <form method="post" action="options.php">
        <?php
        settings_fields('{{ config.basic_info.slug }}_settings');
        do_settings_sections('{{ config.basic_info.slug }}_settings');
        $settings = get_option('{{ config.basic_info.slug }}_settings', array());
        ?>
        
        <table class="form-table">
            {% if config.features.rest_api.enabled %}
            <tr>
                <th scope="row"><?php _e('Enable REST API', '{{ config.basic_info.slug }}'); ?></th>
                <td>
                    <input type="checkbox" name="{{ config.basic_info.slug }}_settings[api_enabled]" value="1" <?php checked(isset($settings['api_enabled']) ? $settings['api_enabled'] : 0, 1); ?> />
                    <p class="description"><?php _e('Enable REST API endpoints for external access.', '{{ config.basic_info.slug }}'); ?></p>
                </td>
            </tr>
            {% endif %}
            
            {% if config.dashboard.enabled %}
            <tr>
                <th scope="row"><?php _e('Enable Dashboard', '{{ config.basic_info.slug }}'); ?></th>
                <td>
                    <input type="checkbox" name="{{ config.basic_info.slug }}_settings[dashboard_enabled]" value="1" <?php checked(isset($settings['dashboard_enabled']) ? $settings['dashboard_enabled'] : 0, 1); ?> />
                    <p class="description"><?php _e('Enable the admin dashboard with analytics.', '{{ config.basic_info.slug }}'); ?></p>
                </td>
            </tr>
            {% endif %}
            
            <tr>
                <th scope="row"><?php _e('Debug Mode', '{{ config.basic_info.slug }}'); ?></th>
                <td>
                    <input type="checkbox" name="{{ config.basic_info.slug }}_settings[debug_mode]" value="1" <?php checked(isset($settings['debug_mode']) ? $settings['debug_mode'] : 0, 1); ?> />
                    <p class="description"><?php _e('Enable debug mode for troubleshooting.', '{{ config.basic_info.slug }}'); ?></p>
                </td>
            </tr>
        </table>
        
        <?php submit_button(); ?>
    </form>
</div>
''',

            'api/rest-api.php': '''<?php
/**
 * REST API functionality
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class {{ config.basic_info.slug|pascalcase }}_REST_API {
    
    private static $instance = null;
    private $namespace = '{{ config.features.rest_api.namespace }}';
    
    public static function get_instance() {
        if (null === self::$instance) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    private function __construct() {
        add_action('rest_api_init', array($this, 'register_routes'));
    }
    
    public function register_routes() {
        {% for endpoint in config.features.rest_api.endpoints %}
        {% set method = endpoint.split(' ')[0] %}
        {% set route = endpoint.split(' ')[1] %}
        register_rest_route($this->namespace, '{{ route }}', array(
            'methods' => '{{ method }}',
            'callback' => array($this, 'handle_{{ route|replace('/', '_')|replace('{', '')|replace('}', '') }}_{{ method|lower }}'),
            'permission_callback' => array($this, 'check_permissions'),
        ));
        {% endfor %}
    }
    
    public function check_permissions($request) {
        {% if config.features.rest_api.auth_enabled %}
        {% if config.features.rest_api.auth_method == 'WordPress Nonce' %}
        return wp_verify_nonce($request->get_header('X-WP-Nonce'), 'wp_rest');
        {% elif config.features.rest_api.auth_method == 'API Key' %}
        $api_key = $request->get_header('X-API-Key');
        return $this->validate_api_key($api_key);
        {% else %}
        return current_user_can('manage_options');
        {% endif %}
        {% else %}
        return true;
        {% endif %}
    }
    
    {% for endpoint in config.features.rest_api.endpoints %}
    {% set method = endpoint.split(' ')[0] %}
    {% set route = endpoint.split(' ')[1] %}
    public function handle_{{ route|replace('/', '_')|replace('{', '')|replace('}', '') }}_{{ method|lower }}($request) {
        // Handle {{ method }} {{ route }}
        $response = array(
            'success' => true,
            'data' => array(),
            'message' => '{{ method }} {{ route }} endpoint'
        );
        
        return new WP_REST_Response($response, 200);
    }
    {% endfor %}
    
    {% if config.features.rest_api.auth_method == 'API Key' %}
    private function validate_api_key($api_key) {
        $valid_keys = get_option('{{ config.basic_info.slug }}_api_keys', array());
        return in_array($api_key, $valid_keys);
    }
    {% endif %}
}
''',

            'api/endpoint.php': '''<?php
/**
 * {{ endpoint_name|title }} endpoint
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class {{ config.basic_info.slug|pascalcase }}_{{ endpoint_name|pascalcase }}_Endpoint {
    
    public function __construct() {
        // Endpoint-specific initialization
    }
    
    public function handle_request($request) {
        $method = $request->get_method();
        
        switch ($method) {
            case 'GET':
                return $this->get($request);
            case 'POST':
                return $this->post($request);
            case 'PUT':
                return $this->put($request);
            case 'DELETE':
                return $this->delete($request);
            default:
                return new WP_Error('invalid_method', 'Method not allowed', array('status' => 405));
        }
    }
    
    private function get($request) {
        // Handle GET request
        return new WP_REST_Response(array(
            'success' => true,
            'data' => array(),
            'message' => 'GET {{ endpoint }}'
        ), 200);
    }
    
    private function post($request) {
        // Handle POST request
        return new WP_REST_Response(array(
            'success' => true,
            'data' => array(),
            'message' => 'POST {{ endpoint }}'
        ), 201);
    }
    
    private function put($request) {
        // Handle PUT request
        return new WP_REST_Response(array(
            'success' => true,
            'data' => array(),
            'message' => 'PUT {{ endpoint }}'
        ), 200);
    }
    
    private function delete($request) {
        // Handle DELETE request
        return new WP_REST_Response(array(
            'success' => true,
            'message' => 'DELETE {{ endpoint }}'
        ), 200);
    }
}
''',

            'database/database-manager.php': '''<?php
/**
 * Database management functionality
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class {{ config.basic_info.slug|pascalcase }}_Database_Manager {
    
    private static $instance = null;
    
    public static function get_instance() {
        if (null === self::$instance) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    private function __construct() {
        // Load model classes
        {% for table in config.database.tables %}
        require_once {{ config.basic_info.slug|upper }}_PLUGIN_DIR . 'includes/database/models/class-{{ table.name }}-model.php';
        {% endfor %}
    }
    
    {% for table in config.database.tables %}
    public function get_{{ table.name }}_model() {
        return new {{ config.basic_info.slug|pascalcase }}_{{ table.name|pascalcase }}_Model();
    }
    {% endfor %}
    
    public function get_table_name($table) {
        global $wpdb;
        return $wpdb->prefix . '{{ config.basic_info.slug }}_' . $table;
    }
    
    public function table_exists($table) {
        global $wpdb;
        $table_name = $this->get_table_name($table);
        return $wpdb->get_var("SHOW TABLES LIKE '$table_name'") === $table_name;
    }
}
''',

            'database/model.php': '''<?php
/**
 * {{ table.name|title }} model
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class {{ config.basic_info.slug|pascalcase }}_{{ table.name|pascalcase }}_Model {
    
    private $table_name;
    
    public function __construct() {
        global $wpdb;
        $this->table_name = $wpdb->prefix . '{{ config.basic_info.slug }}_{{ table.name }}';
    }
    
    {% if 'Create' in config.database.crud.features %}
    public function create($data) {
        global $wpdb;
        
        $data = $this->sanitize_data($data);
        
        $result = $wpdb->insert(
            $this->table_name,
            $data,
            $this->get_format_array($data)
        );
        
        if ($result === false) {
            return new WP_Error('db_error', 'Failed to create record');
        }
        
        return $wpdb->insert_id;
    }
    {% endif %}
    
    {% if 'Read' in config.database.crud.features %}
    public function get($id) {
        global $wpdb;
        
        $result = $wpdb->get_row(
            $wpdb->prepare("SELECT * FROM {$this->table_name} WHERE id = %d", $id),
            ARRAY_A
        );
        
        return $result;
    }
    {% endif %}
    
    {% if 'Update' in config.database.crud.features %}
    public function update($id, $data) {
        global $wpdb;
        
        $data = $this->sanitize_data($data);
        
        $result = $wpdb->update(
            $this->table_name,
            $data,
            array('id' => $id),
            $this->get_format_array($data),
            array('%d')
        );
        
        return $result !== false;
    }
    {% endif %}
    
    {% if 'Delete' in config.database.crud.features %}
    public function delete($id) {
        global $wpdb;
        
        $result = $wpdb->delete(
            $this->table_name,
            array('id' => $id),
            array('%d')
        );
        
        return $result !== false;
    }
    {% endif %}
    
    {% if 'List' in config.database.crud.features %}
    public function get_all($limit = 20, $offset = 0) {
        global $wpdb;
        
        $results = $wpdb->get_results(
            $wpdb->prepare(
                "SELECT * FROM {$this->table_name} ORDER BY created_at DESC LIMIT %d OFFSET %d",
                $limit,
                $offset
            ),
            ARRAY_A
        );
        
        return $results;
    }
    {% endif %}
    
    {% if 'Search' in config.database.crud.features %}
    public function search($query, $limit = 20, $offset = 0) {
        global $wpdb;
        
        $search_query = '%' . $wpdb->esc_like($query) . '%';
        
        $results = $wpdb->get_results(
            $wpdb->prepare(
                "SELECT * FROM {$this->table_name} WHERE {% for column in table.columns %}{{ column.name }} LIKE %s{% if not loop.last %} OR {% endif %}{% endfor %} ORDER BY created_at DESC LIMIT %d OFFSET %d",
                {% for column in table.columns %}$search_query,{% endfor %}
                $limit,
                $offset
            ),
            ARRAY_A
        );
        
        return $results;
    }
    {% endif %}
    
    public function get_count() {
        global $wpdb;
        
        return $wpdb->get_var("SELECT COUNT(*) FROM {$this->table_name}");
    }
    
    private function sanitize_data($data) {
        $sanitized = array();
        
        {% for column in table.columns %}
        if (isset($data['{{ column.name }}'])) {
            {% if column.type in ['VARCHAR', 'TEXT'] %}
            $sanitized['{{ column.name }}'] = sanitize_text_field($data['{{ column.name }}']);
            {% elif column.type in ['INT', 'BIGINT'] %}
            $sanitized['{{ column.name }}'] = intval($data['{{ column.name }}']);
            {% elif column.type == 'DECIMAL' %}
            $sanitized['{{ column.name }}'] = floatval($data['{{ column.name }}']);
            {% elif column.type == 'BOOLEAN' %}
            $sanitized['{{ column.name }}'] = (bool) $data['{{ column.name }}'];
            {% else %}
            $sanitized['{{ column.name }}'] = $data['{{ column.name }}'];
            {% endif %}
        }
        {% endfor %}
        
        return $sanitized;
    }
    
    private function get_format_array($data) {
        $formats = array();
        
        {% for column in table.columns %}
        if (isset($data['{{ column.name }}'])) {
            {% if column.type in ['VARCHAR', 'TEXT'] %}
            $formats[] = '%s';
            {% elif column.type in ['INT', 'BIGINT'] %}
            $formats[] = '%d';
            {% elif column.type == 'DECIMAL' %}
            $formats[] = '%f';
            {% else %}
            $formats[] = '%s';
            {% endif %}
        }
        {% endfor %}
        
        return $formats;
    }
}
''',

            'shortcodes/shortcode-manager.php': '''<?php
/**
 * Shortcode management functionality
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class {{ config.basic_info.slug|pascalcase }}_Shortcode_Manager {
    
    private static $instance = null;
    
    public static function get_instance() {
        if (null === self::$instance) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    private function __construct() {
        $this->register_shortcodes();
    }
    
    private function register_shortcodes() {
        {% for shortcode in config.shortcodes.shortcodes %}
        add_shortcode('{{ shortcode.name }}', array($this, 'render_{{ shortcode.name|snakecase }}'));
        {% endfor %}
    }
    
    {% for shortcode in config.shortcodes.shortcodes %}
    public function render_{{ shortcode.name|snakecase }}($atts, $content = null) {
        $atts = shortcode_atts(array(
            {% for attr in shortcode.attributes %}
            '{{ attr.name }}' => '{{ attr.default }}',
            {% endfor %}
        ), $atts, '{{ shortcode.name }}');
        
        ob_start();
        ?>
        <div class="{{ config.basic_info.slug }}-shortcode {{ config.basic_info.slug }}-{{ shortcode.name }}">
            <h3><?php echo esc_html('{{ shortcode.name|title }}'); ?></h3>
            <p><?php echo esc_html('{{ shortcode.description }}'); ?></p>
            {% for attr in shortcode.attributes %}
            <p><strong>{{ attr.name|title }}:</strong> <?php echo esc_html($atts['{{ attr.name }}']); ?></p>
            {% endfor %}
            {% if content %}
            <div class="shortcode-content">
                <?php echo do_shortcode($content); ?>
            </div>
            {% endif %}
        </div>
        <?php
        return ob_get_clean();
    }
    {% endfor %}
}
''',

            'shortcodes/shortcode.php': '''<?php
/**
 * {{ shortcode.name|title }} shortcode
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class {{ config.basic_info.slug|pascalcase }}_{{ shortcode.name|pascalcase }}_Shortcode {
    
    public function __construct() {
        add_shortcode('{{ shortcode.name }}', array($this, 'render'));
    }
    
    public function render($atts, $content = null) {
        $atts = shortcode_atts(array(
            {% for attr in shortcode.attributes %}
            '{{ attr.name }}' => '{{ attr.default }}',
            {% endfor %}
        ), $atts, '{{ shortcode.name }}');
        
        return $this->generate_output($atts, $content);
    }
    
    private function generate_output($atts, $content) {
        ob_start();
        ?>
        <div class="{{ config.basic_info.slug }}-shortcode-{{ shortcode.name }}">
            <!-- Shortcode output here -->
            <h4><?php echo esc_html('{{ shortcode.description }}'); ?></h4>
            {% for attr in shortcode.attributes %}
            <p><strong>{{ attr.name|title }}:</strong> <?php echo esc_html($atts['{{ attr.name }}']); ?></p>
            {% endfor %}
            {% if content %}
            <div class="content">
                <?php echo do_shortcode($content); ?>
            </div>
            {% endif %}
        </div>
        <?php
        return ob_get_clean();
    }
}
''',

            'dashboard/dashboard.php': '''<?php
/**
 * Dashboard functionality
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class {{ config.basic_info.slug|pascalcase }}_Dashboard {
    
    private static $instance = null;
    
    public static function get_instance() {
        if (null === self::$instance) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    private function __construct() {
        add_action('wp_ajax_{{ config.basic_info.slug }}_dashboard_data', array($this, 'get_dashboard_data'));
    }
    
    public static function render() {
        ?>
        <div class="wrap">
            <h1><?php _e('Dashboard', '{{ config.basic_info.slug }}'); ?></h1>
            
            <div class="dashboard-widgets-wrap">
                {% if 'Statistics Cards' in config.dashboard.components %}
                <div class="dashboard-widget">
                    <?php self::render_statistics_cards(); ?>
                </div>
                {% endif %}
                
                {% if 'Charts' in config.dashboard.components %}
                <div class="dashboard-widget">
                    <?php self::render_charts(); ?>
                </div>
                {% endif %}
                
                {% if 'Data Tables' in config.dashboard.components %}
                <div class="dashboard-widget">
                    <?php self::render_data_tables(); ?>
                </div>
                {% endif %}
                
                {% if 'Recent Activity' in config.dashboard.components %}
                <div class="dashboard-widget">
                    <?php self::render_recent_activity(); ?>
                </div>
                {% endif %}
            </div>
        </div>
        <?php
    }
    
    {% if 'Statistics Cards' in config.dashboard.components %}
    private static function render_statistics_cards() {
        ?>
        <div class="stats-cards">
            <h2><?php _e('Statistics', '{{ config.basic_info.slug }}'); ?></h2>
            <div class="stats-grid">
                {% if config.database.enabled %}
                {% for table in config.database.tables %}
                <div class="stat-card">
                    <h3><?php echo esc_html('{{ table.name|title }}'); ?></h3>
                    <div class="stat-number">
                        <?php
                        $model = {{ config.basic_info.slug|pascalcase }}_Database_Manager::get_instance()->get_{{ table.name }}_model();
                        echo esc_html($model->get_count());
                        ?>
                    </div>
                </div>
                {% endfor %}
                {% endif %}
            </div>
        </div>
        <?php
    }
    {% endif %}
    
    {% if 'Charts' in config.dashboard.components %}
    private static function render_charts() {
        ?>
        <div class="charts-section">
            <h2><?php _e('Charts', '{{ config.basic_info.slug }}'); ?></h2>
            <canvas id="{{ config.basic_info.slug }}-chart" width="400" height="200"></canvas>
        </div>
        <script>
        // Chart.js implementation would go here
        </script>
        <?php
    }
    {% endif %}
    
    {% if 'Data Tables' in config.dashboard.components %}
    private static function render_data_tables() {
        ?>
        <div class="data-tables-section">
            <h2><?php _e('Data Tables', '{{ config.basic_info.slug }}'); ?></h2>
            {% if config.database.enabled %}
            {% for table in config.database.tables %}
            <div class="data-table">
                <h3><?php echo esc_html('{{ table.name|title }}'); ?></h3>
                <table class="wp-list-table widefat fixed striped">
                    <thead>
                        <tr>
                            <th>ID</th>
                            {% for column in table.columns %}
                            <th><?php echo esc_html('{{ column.name|title }}'); ?></th>
                            {% endfor %}
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        <?php
                        $model = {{ config.basic_info.slug|pascalcase }}_Database_Manager::get_instance()->get_{{ table.name }}_model();
                        $items = $model->get_all(10);
                        foreach ($items as $item) {
                            echo '<tr>';
                            echo '<td>' . esc_html($item['id']) . '</td>';
                            {% for column in table.columns %}
                            echo '<td>' . esc_html($item['{{ column.name }}']) . '</td>';
                            {% endfor %}
                            echo '<td><a href="#" class="button">Edit</a> <a href="#" class="button">Delete</a></td>';
                            echo '</tr>';
                        }
                        ?>
                    </tbody>
                </table>
            </div>
            {% endfor %}
            {% endif %}
        </div>
        <?php
    }
    {% endif %}
    
    {% if 'Recent Activity' in config.dashboard.components %}
    private static function render_recent_activity() {
        ?>
        <div class="recent-activity">
            <h2><?php _e('Recent Activity', '{{ config.basic_info.slug }}'); ?></h2>
            <ul class="activity-list">
                <li><?php _e('Plugin activated', '{{ config.basic_info.slug }}'); ?> - <?php echo esc_html(date('Y-m-d H:i:s')); ?></li>
                <li><?php _e('Settings updated', '{{ config.basic_info.slug }}'); ?> - <?php echo esc_html(date('Y-m-d H:i:s')); ?></li>
            </ul>
        </div>
        <?php
    }
    {% endif %}
    
    public function get_dashboard_data() {
        check_ajax_referer('{{ config.basic_info.slug }}_nonce', 'nonce');
        
        $data = array(
            'success' => true,
            'data' => array(
                'stats' => $this->get_statistics(),
                'charts' => $this->get_chart_data(),
                'activity' => $this->get_recent_activity()
            )
        );
        
        wp_send_json($data);
    }
    
    private function get_statistics() {
        $stats = array();
        
        {% if config.database.enabled %}
        {% for table in config.database.tables %}
        $model = {{ config.basic_info.slug|pascalcase }}_Database_Manager::get_instance()->get_{{ table.name }}_model();
        $stats['{{ table.name }}'] = $model->get_count();
        {% endfor %}
        {% endif %}
        
        return $stats;
    }
    
    private function get_chart_data() {
        return array(
            'labels' => array('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'),
            'data' => array(10, 20, 30, 40, 50, 60)
        );
    }
    
    private function get_recent_activity() {
        return array(
            array('action' => 'Plugin activated', 'time' => date('Y-m-d H:i:s')),
            array('action' => 'Settings updated', 'time' => date('Y-m-d H:i:s'))
        );
    }
}
''',

            'dashboard/widgets/widget.php': '''<?php
/**
 * {{ component }} widget
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class {{ config.basic_info.slug|pascalcase }}_{{ widget_name|pascalcase }}_Widget {
    
    public function __construct() {
        add_action('wp_dashboard_setup', array($this, 'add_dashboard_widget'));
    }
    
    public function add_dashboard_widget() {
        wp_add_dashboard_widget(
            '{{ config.basic_info.slug }}_{{ widget_name }}',
            '{{ component }}',
            array($this, 'render_widget')
        );
    }
    
    public function render_widget() {
        ?>
        <div class="{{ config.basic_info.slug }}-widget {{ widget_name }}">
            <h4><?php echo esc_html('{{ component }}'); ?></h4>
            <p><?php _e('Widget content for {{ component }}.', '{{ config.basic_info.slug }}'); ?></p>
        </div>
        <?php
    }
}
''',

            'assets/css/admin.css': '''/* Admin Styles for {{ config.basic_info.name }} */

.{{ config.basic_info.slug }}-admin {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

.{{ config.basic_info.slug }}-admin .card {
    background: #fff;
    border: 1px solid #ccd0d4;
    border-radius: 4px;
    padding: 20px;
    margin: 20px 0;
    box-shadow: 0 1px 1px rgba(0,0,0,.04);
}

.{{ config.basic_info.slug }}-admin .stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 20px;
    margin: 20px 0;
}

.{{ config.basic_info.slug }}-admin .stat-card {
    background: #f8f9fa;
    border: 1px solid #e1e5e9;
    border-radius: 8px;
    padding: 20px;
    text-align: center;
}

.{{ config.basic_info.slug }}-admin .stat-card h3 {
    margin: 0 0 10px 0;
    color: #555;
    font-size: 14px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.{{ config.basic_info.slug }}-admin .stat-number {
    font-size: 32px;
    font-weight: bold;
    color: #0073aa;
}

.{{ config.basic_info.slug }}-admin .dashboard-widgets-wrap {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 20px;
}

.{{ config.basic_info.slug }}-admin .dashboard-widget {
    background: #fff;
    border: 1px solid #ccd0d4;
    border-radius: 4px;
    padding: 20px;
}

.{{ config.basic_info.slug }}-admin .activity-list {
    list-style: none;
    padding: 0;
    margin: 0;
}

.{{ config.basic_info.slug }}-admin .activity-list li {
    padding: 10px 0;
    border-bottom: 1px solid #eee;
}

.{{ config.basic_info.slug }}-admin .activity-list li:last-child {
    border-bottom: none;
}

{% if config.dashboard.enabled and 'Charts' in config.dashboard.components %}
.{{ config.basic_info.slug }}-admin .charts-section {
    margin: 20px 0;
}

.{{ config.basic_info.slug }}-admin #{{ config.basic_info.slug }}-chart {
    max-width: 100%;
    height: auto;
}
{% endif %}

{% if config.shortcodes.enabled %}
.{{ config.basic_info.slug }}-admin .shortcode-preview {
    background: #f8f9fa;
    border: 1px solid #e1e5e9;
    border-radius: 4px;
    padding: 15px;
    margin: 10px 0;
    font-family: monospace;
}
{% endif %}

/* Responsive design */
@media (max-width: 768px) {
    .{{ config.basic_info.slug }}-admin .stats-grid {
        grid-template-columns: 1fr;
    }
    
    .{{ config.basic_info.slug }}-admin .dashboard-widgets-wrap {
        grid-template-columns: 1fr;
    }
}
''',

            'assets/css/frontend.css': '''/* Frontend Styles for {{ config.basic_info.name }} */

.{{ config.basic_info.slug }}-container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
}

{% if config.shortcodes.enabled %}
{% for shortcode in config.shortcodes.shortcodes %}
.{{ config.basic_info.slug }}-shortcode-{{ shortcode.name }} {
    background: #f8f9fa;
    border: 1px solid #e1e5e9;
    border-radius: 8px;
    padding: 20px;
    margin: 20px 0;
}

.{{ config.basic_info.slug }}-shortcode-{{ shortcode.name }} h4 {
    margin: 0 0 15px 0;
    color: #333;
    font-size: 18px;
}

.{{ config.basic_info.slug }}-shortcode-{{ shortcode.name }} .content {
    margin-top: 15px;
    padding-top: 15px;
    border-top: 1px solid #e1e5e9;
}
{% endfor %}
{% endif %}

.{{ config.basic_info.slug }}-widget {
    background: #fff;
    border: 1px solid #ddd;
    border-radius: 4px;
    padding: 15px;
    margin: 15px 0;
}

.{{ config.basic_info.slug }}-widget h4 {
    margin: 0 0 10px 0;
    color: #333;
    font-size: 16px;
}

.{{ config.basic_info.slug }}-button {
    background: #0073aa;
    color: #fff;
    border: none;
    border-radius: 4px;
    padding: 10px 20px;
    cursor: pointer;
    text-decoration: none;
    display: inline-block;
    transition: background-color 0.3s ease;
}

.{{ config.basic_info.slug }}-button:hover {
    background: #005a87;
    color: #fff;
}

.{{ config.basic_info.slug }}-form {
    max-width: 600px;
    margin: 20px 0;
}

.{{ config.basic_info.slug }}-form .form-group {
    margin-bottom: 20px;
}

.{{ config.basic_info.slug }}-form label {
    display: block;
    margin-bottom: 5px;
    font-weight: bold;
    color: #333;
}

.{{ config.basic_info.slug }}-form input,
.{{ config.basic_info.slug }}-form textarea,
.{{ config.basic_info.slug }}-form select {
    width: 100%;
    padding: 10px;
    border: 1px solid #ddd;
    border-radius: 4px;
    font-size: 14px;
}

.{{ config.basic_info.slug }}-form input:focus,
.{{ config.basic_info.slug }}-form textarea:focus,
.{{ config.basic_info.slug }}-form select:focus {
    outline: none;
    border-color: #0073aa;
    box-shadow: 0 0 0 2px rgba(0, 115, 170, 0.1);
}

/* Responsive design */
@media (max-width: 768px) {
    .{{ config.basic_info.slug }}-container {
        padding: 10px;
    }
    
    .{{ config.basic_info.slug }}-form {
        max-width: 100%;
    }
}
''',

            'assets/js/admin.js': '''/* Admin JavaScript for {{ config.basic_info.name }} */

(function($) {
    'use strict';
    
    $(document).ready(function() {
        // Initialize admin functionality
        {{ config.basic_info.slug|camelcase }}Admin.init();
    });
    
    var {{ config.basic_info.slug|camelcase }}Admin = {
        
        init: function() {
            this.bindEvents();
            {% if config.dashboard.enabled %}
            this.initDashboard();
            {% endif %}
            {% if config.features.rest_api.enabled %}
            this.initAPI();
            {% endif %}
        },
        
        bindEvents: function() {
            // Settings form submission
            $('#{{ config.basic_info.slug }}-settings-form').on('submit', this.saveSettings);
            
            // Dashboard refresh
            $('.{{ config.basic_info.slug }}-refresh').on('click', this.refreshDashboard);
            
            {% if config.database.enabled %}
            // CRUD operations
            $('.{{ config.basic_info.slug }}-delete').on('click', this.deleteItem);
            $('.{{ config.basic_info.slug }}-edit').on('click', this.editItem);
            {% endif %}
        },
        
        {% if config.dashboard.enabled %}
        initDashboard: function() {
            this.loadDashboardData();
            
            {% if 'Charts' in config.dashboard.components %}
            this.initCharts();
            {% endif %}
        },
        
        loadDashboardData: function() {
            $.ajax({
                url: {{ config.basic_info.slug|camelcase }}Ajax.ajaxurl,
                type: 'POST',
                data: {
                    action: '{{ config.basic_info.slug }}_dashboard_data',
                    nonce: {{ config.basic_info.slug|camelcase }}Ajax.nonce
                },
                success: function(response) {
                    if (response.success) {
                        {{ config.basic_info.slug|camelcase }}Admin.updateDashboard(response.data);
                    }
                }
            });
        },
        
        updateDashboard: function(data) {
            // Update statistics
            if (data.stats) {
                $.each(data.stats, function(key, value) {
                    $('.stat-' + key + ' .stat-number').text(value);
                });
            }
            
            // Update charts
            if (data.charts) {
                this.updateCharts(data.charts);
            }
        },
        
        {% if 'Charts' in config.dashboard.components %}
        initCharts: function() {
            // Initialize Chart.js charts
            var ctx = document.getElementById('{{ config.basic_info.slug }}-chart');
            if (ctx) {
                this.chart = new Chart(ctx, {
                    type: 'bar',
                    data: {
                        labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                        datasets: [{
                            label: 'Data',
                            data: [10, 20, 30, 40, 50, 60],
                            backgroundColor: 'rgba(0, 115, 170, 0.8)'
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false
                    }
                });
            }
        },
        
        updateCharts: function(data) {
            if (this.chart && data.labels && data.data) {
                this.chart.data.labels = data.labels;
                this.chart.data.datasets[0].data = data.data;
                this.chart.update();
            }
        },
        {% endif %}
        {% endif %}
        
        {% if config.features.rest_api.enabled %}
        initAPI: function() {
            // API testing functionality
            $('.{{ config.basic_info.slug }}-test-api').on('click', this.testAPI);
        },
        
        testAPI: function(e) {
            e.preventDefault();
            
            var endpoint = $(this).data('endpoint');
            var method = $(this).data('method') || 'GET';
            
            $.ajax({
                url: '/wp-json/{{ config.features.rest_api.namespace }}/' + endpoint,
                type: method,
                beforeSend: function(xhr) {
                    {% if config.features.rest_api.auth_method == 'WordPress Nonce' %}
                    xhr.setRequestHeader('X-WP-Nonce', {{ config.basic_info.slug|camelcase }}Ajax.nonce);
                    {% endif %}
                },
                success: function(response) {
                    console.log('API Response:', response);
                    alert('API test successful! Check console for details.');
                },
                error: function(xhr, status, error) {
                    console.error('API Error:', error);
                    alert('API test failed: ' + error);
                }
            });
        },
        {% endif %}
        
        saveSettings: function(e) {
            e.preventDefault();
            
            var $form = $(this);
            var $submit = $form.find('input[type="submit"]');
            
            $submit.prop('disabled', true).val('Saving...');
            
            $.ajax({
                url: $form.attr('action'),
                type: 'POST',
                data: $form.serialize(),
                success: function(response) {
                    $submit.prop('disabled', false).val('Save Changes');
                    $('.notice').remove();
                    $form.before('<div class="notice notice-success"><p>Settings saved successfully!</p></div>');
                },
                error: function() {
                    $submit.prop('disabled', false).val('Save Changes');
                    $('.notice').remove();
                    $form.before('<div class="notice notice-error"><p>Error saving settings!</p></div>');
                }
            });
        },
        
        refreshDashboard: function(e) {
            e.preventDefault();
            {{ config.basic_info.slug|camelcase }}Admin.loadDashboardData();
        },
        
        {% if config.database.enabled %}
        deleteItem: function(e) {
            e.preventDefault();
            
            if (!confirm('Are you sure you want to delete this item?')) {
                return;
            }
            
            var $button = $(this);
            var itemId = $button.data('id');
            var table = $button.data('table');
            
            $.ajax({
                url: {{ config.basic_info.slug|camelcase }}Ajax.ajaxurl,
                type: 'POST',
                data: {
                    action: '{{ config.basic_info.slug }}_delete_item',
                    id: itemId,
                    table: table,
                    nonce: {{ config.basic_info.slug|camelcase }}Ajax.nonce
                },
                success: function(response) {
                    if (response.success) {
                        $button.closest('tr').fadeOut();
                    } else {
                        alert('Error deleting item: ' + response.data);
                    }
                }
            });
        },
        
        editItem: function(e) {
            e.preventDefault();
            
            var itemId = $(this).data('id');
            var table = $(this).data('table');
            
            // Open edit modal or redirect to edit page
            window.location.href = '?page={{ config.basic_info.slug }}&action=edit&table=' + table + '&id=' + itemId;
        }
        {% endif %}
    };
    
})(jQuery);
''',

            'assets/js/frontend.js': '''/* Frontend JavaScript for {{ config.basic_info.name }} */

(function($) {
    'use strict';
    
    $(document).ready(function() {
        // Initialize frontend functionality
        {{ config.basic_info.slug|camelcase }}Frontend.init();
    });
    
    var {{ config.basic_info.slug|camelcase }}Frontend = {
        
        init: function() {
            this.bindEvents();
            {% if config.shortcodes.enabled %}
            this.initShortcodes();
            {% endif %}
        },
        
        bindEvents: function() {
            // Form submissions
            $('.{{ config.basic_info.slug }}-form').on('submit', this.handleFormSubmit);
            
            // Button clicks
            $('.{{ config.basic_info.slug }}-button').on('click', this.handleButtonClick);
        },
        
        {% if config.shortcodes.enabled %}
        initShortcodes: function() {
            // Initialize shortcode functionality
            {% for shortcode in config.shortcodes.shortcodes %}
            this.init{{ shortcode.name|pascalcase }}Shortcode();
            {% endfor %}
        },
        
        {% for shortcode in config.shortcodes.shortcodes %}
        init{{ shortcode.name|pascalcase }}Shortcode: function() {
            $('.{{ config.basic_info.slug }}-shortcode-{{ shortcode.name }}').each(function() {
                var $shortcode = $(this);
                // Initialize {{ shortcode.name }} shortcode functionality
                
                {% for attr in shortcode.attributes %}
                {% if attr.type == 'boolean' %}
                if ($shortcode.data('{{ attr.name }}')) {
                    $shortcode.addClass('{{ attr.name }}-enabled');
                }
                {% endif %}
                {% endfor %}
            });
        },
        {% endfor %}
        {% endif %}
        
        handleFormSubmit: function(e) {
            e.preventDefault();
            
            var $form = $(this);
            var $submit = $form.find('button[type="submit"], input[type="submit"]');
            
            $submit.prop('disabled', true);
            
            $.ajax({
                url: $form.attr('action') || window.location.href,
                type: $form.attr('method') || 'POST',
                data: $form.serialize(),
                success: function(response) {
                    $submit.prop('disabled', false);
                    
                    if (response.success) {
                        {{ config.basic_info.slug|camelcase }}Frontend.showMessage('Success!', 'success');
                        $form[0].reset();
                    } else {
                        {{ config.basic_info.slug|camelcase }}Frontend.showMessage(response.data || 'Error occurred', 'error');
                    }
                },
                error: function() {
                    $submit.prop('disabled', false);
                    {{ config.basic_info.slug|camelcase }}Frontend.showMessage('Network error occurred', 'error');
                }
            });
        },
        
        handleButtonClick: function(e) {
            var $button = $(this);
            var action = $button.data('action');
            
            if (action) {
                e.preventDefault();
                {{ config.basic_info.slug|camelcase }}Frontend.performAction(action, $button);
            }
        },
        
        performAction: function(action, $button) {
            switch (action) {
                case 'load-more':
                    this.loadMore($button);
                    break;
                case 'toggle':
                    this.toggle($button);
                    break;
                default:
                    console.log('Unknown action:', action);
            }
        },
        
        loadMore: function($button) {
            var page = parseInt($button.data('page') || 1) + 1;
            var container = $button.data('container');
            
            $.ajax({
                url: window.location.href,
                type: 'GET',
                data: {
                    action: 'load_more',
                    page: page
                },
                success: function(response) {
                    if (response.success && response.data) {
                        $(container).append(response.data);
                        $button.data('page', page);
                        
                        if (!response.has_more) {
                            $button.hide();
                        }
                    }
                }
            });
        },
        
        toggle: function($button) {
            var target = $button.data('target');
            $(target).slideToggle();
            $button.text($button.text() === 'Show' ? 'Hide' : 'Show');
        },
        
        showMessage: function(message, type) {
            var $message = $('<div class="{{ config.basic_info.slug }}-message ' + type + '">' + message + '</div>');
            
            $('body').prepend($message);
            
            setTimeout(function() {
                $message.fadeOut(function() {
                    $message.remove();
                });
            }, 3000);
        }
    };
    
})(jQuery);
'''
        }

