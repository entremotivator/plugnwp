import streamlit as st
import os
import zipfile
import tempfile
from datetime import datetime
from components.plugin_generator import PluginGenerator
from components.template_manager import TemplateManager
from utils.file_utils import create_plugin_structure

# Configure Streamlit page
st.set_page_config(
    page_title="WordPress Plugin Generator",
    page_icon="🔌",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for light blue theme
st.markdown("""
<style>
    .main {
        background-color: #f0f8ff;
    }
    .stSidebar {
        background-color: #e6f3ff;
    }
    .stButton > button {
        background-color: #4a90e2;
        color: white;
        border-radius: 10px;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: bold;
    }
    .stButton > button:hover {
        background-color: #357abd;
    }
    .stSelectbox > div > div {
        background-color: white;
    }
    .stTextInput > div > div > input {
        background-color: white;
    }
    .stTextArea > div > div > textarea {
        background-color: white;
    }
    .feature-card {
        background-color: white;
        padding: 1rem;
        border-radius: 10px;
        border: 2px solid #4a90e2;
        margin: 0.5rem 0;
    }
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 5px;
        border: 1px solid #c3e6cb;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.title("🔌 WordPress Plugin Generator")
    st.markdown("### Create professional WordPress plugins with REST API, database, dashboard, and more!")
    
    # Initialize session state
    if 'plugin_config' not in st.session_state:
        st.session_state.plugin_config = {}
    
    # Sidebar for navigation
    with st.sidebar:
        st.header("🛠️ Plugin Configuration")
        
        # Plugin Basic Information
        st.subheader("📋 Basic Information")
        plugin_name = st.text_input("Plugin Name", placeholder="My Awesome Plugin")
        plugin_slug = st.text_input("Plugin Slug", placeholder="my-awesome-plugin")
        plugin_description = st.text_area("Description", placeholder="A brief description of your plugin")
        plugin_version = st.text_input("Version", value="1.0.0")
        author_name = st.text_input("Author Name", placeholder="Your Name")
        author_email = st.text_input("Author Email", placeholder="your.email@example.com")
        
        # WordPress Requirements
        st.subheader("📦 WordPress Requirements")
        wp_min_version = st.selectbox("Minimum WordPress Version", 
                                     ["5.0", "5.5", "6.0", "6.1", "6.2", "6.3", "6.4"], 
                                     index=6)
        php_min_version = st.selectbox("Minimum PHP Version", 
                                      ["7.4", "8.0", "8.1", "8.2", "8.3"], 
                                      index=2)
    
    # Main content area with tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🚀 Features", "🗄️ Database", "📊 Dashboard", "🔗 Shortcodes", "📁 Generate"])
    
    with tab1:
        st.header("🚀 Plugin Features")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="feature-card">', unsafe_allow_html=True)
            st.subheader("🌐 REST API")
            enable_rest_api = st.checkbox("Enable REST API", value=True)
            if enable_rest_api:
                api_namespace = st.text_input("API Namespace", value="myplugin/v1")
                enable_auth = st.checkbox("Enable Authentication", value=True)
                auth_method = st.selectbox("Authentication Method", 
                                         ["WordPress Nonce", "JWT Token", "API Key"])
                
                st.write("**API Endpoints:**")
                endpoints = st.text_area("Endpoints (one per line)", 
                                       placeholder="GET /items\nPOST /items\nPUT /items/{id}\nDELETE /items/{id}", key="api_endpoints")
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div class="feature-card">', unsafe_allow_html=True)
            st.subheader("🔧 Admin Features")
            enable_admin_menu = st.checkbox("Admin Menu", value=True)
            enable_settings_page = st.checkbox("Settings Page", value=True)
            enable_user_roles = st.checkbox("Custom User Roles", value=False)
            if enable_user_roles:
                custom_roles = st.text_area("Custom Roles (one per line)", 
                                          placeholder="plugin_manager\nplugin_user", key="custom_roles")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="feature-card">', unsafe_allow_html=True)
            st.subheader("🎨 Frontend Features")
            enable_public_pages = st.checkbox("Public Pages", value=True)
            enable_widgets = st.checkbox("Custom Widgets", value=False)
            enable_blocks = st.checkbox("Gutenberg Blocks", value=False)
            if enable_blocks:
                block_types = st.text_area("Block Types (one per line)", 
                                         placeholder="custom-card\ncustom-gallery", key="block_types")
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div class="feature-card">', unsafe_allow_html=True)
            st.subheader("📧 Integrations")
            enable_email = st.checkbox("Email Notifications", value=False)
            enable_cron = st.checkbox("Scheduled Tasks", value=False)
            enable_cache = st.checkbox("Caching System", value=False)
            enable_logs = st.checkbox("Activity Logs", value=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    with tab2:
        st.header("🗄️ Database Configuration")
        
        enable_database = st.checkbox("Enable Custom Database Tables", value=True)
        
        if enable_database:
            st.subheader("📋 Database Tables")
            
            # Table configuration
            num_tables = st.number_input("Number of Tables", min_value=1, max_value=10, value=1)
            
            tables_config = []
            for i in range(num_tables):
                with st.expander(f"Table {i+1} Configuration"):
                    table_name = st.text_input(f"Table Name {i+1}", value=f"custom_table_{i+1}")
                    
                    # Columns configuration
                    st.write("**Columns:**")
                    num_columns = st.number_input(f"Number of Columns for {table_name}", 
                                                min_value=1, max_value=20, value=3, key=f"cols_{i}")
                    
                    columns = []
                    for j in range(num_columns):
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            col_name = st.text_input(f"Column {j+1} Name", 
                                                   value=f"column_{j+1}", key=f"col_name_{i}_{j}")
                        with col2:
                            col_type = st.selectbox(f"Type", 
                                                  ["VARCHAR", "TEXT", "INT", "BIGINT", "DECIMAL", "DATE", "DATETIME", "BOOLEAN"],
                                                  key=f"col_type_{i}_{j}")
                        with col3:
                            col_length = st.text_input(f"Length", value="255", key=f"col_length_{i}_{j}")
                        with col4:
                            col_null = st.checkbox(f"Allow NULL", key=f"col_null_{i}_{j}")
                        
                        columns.append({
                            'name': col_name,
                            'type': col_type,
                            'length': col_length,
                            'null': col_null
                        })
                    
                    tables_config.append({
                        'name': table_name,
                        'columns': columns
                    })
            
            # CRUD Operations
            st.subheader("🔄 CRUD Operations")
            enable_crud = st.checkbox("Generate CRUD Operations", value=True)
            if enable_crud:
                crud_features = st.multiselect("CRUD Features", 
                                             ["Create", "Read", "Update", "Delete", "List", "Search", "Pagination"],
                                             default=["Create", "Read", "Update", "Delete", "List"])
    
    with tab3:
        st.header("📊 Dashboard Configuration")
        
        enable_dashboard = st.checkbox("Enable Admin Dashboard", value=True)
        
        if enable_dashboard:
            st.subheader("📈 Dashboard Components")
            
            dashboard_components = st.multiselect("Dashboard Widgets", 
                                                ["Statistics Cards", "Charts", "Data Tables", "Recent Activity", 
                                                 "Quick Actions", "System Status", "User Analytics"],
                                                default=["Statistics Cards", "Data Tables", "Recent Activity"])
            
            # Chart configuration
            if "Charts" in dashboard_components:
                st.subheader("📊 Chart Configuration")
                chart_types = st.multiselect("Chart Types", 
                                           ["Line Chart", "Bar Chart", "Pie Chart", "Donut Chart", "Area Chart"],
                                           default=["Bar Chart", "Pie Chart"])
            
            # Data table configuration
            if "Data Tables" in dashboard_components:
                st.subheader("📋 Data Table Configuration")
                enable_export = st.checkbox("Enable Data Export", value=True)
                export_formats = st.multiselect("Export Formats", 
                                               ["CSV", "Excel", "PDF"],
                                               default=["CSV", "Excel"])
                enable_filters = st.checkbox("Enable Table Filters", value=True)
                enable_sorting = st.checkbox("Enable Column Sorting", value=True)
    
    with tab4:
        st.header("🔗 Shortcode Configuration")
        
        enable_shortcodes = st.checkbox("Enable Shortcodes", value=True)
        
        if enable_shortcodes:
            st.subheader("📝 Shortcode Definitions")
            
            num_shortcodes = st.number_input("Number of Shortcodes", min_value=1, max_value=10, value=2)
            
            shortcodes_config = []
            for i in range(num_shortcodes):
                with st.expander(f"Shortcode {i+1} Configuration"):
                    shortcode_name = st.text_input(f"Shortcode Name {i+1}", 
                                                 value=f"my_shortcode_{i+1}")
                    shortcode_description = st.text_area(f"Description", 
                                                       placeholder="What does this shortcode do?", key=f"shortcode_desc_{i}")
                    
                    # Shortcode attributes
                    st.write("**Attributes:**")
                    num_attributes = st.number_input(f"Number of Attributes", 
                                                   min_value=0, max_value=10, value=2, key=f"attr_{i}")
                    
                    attributes = []
                    for j in range(num_attributes):
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            attr_name = st.text_input(f"Attribute {j+1} Name", 
                                                    value=f"attr_{j+1}", key=f"attr_name_{i}_{j}")
                        with col2:
                            attr_type = st.selectbox(f"Type", 
                                                   ["string", "integer", "boolean", "array"],
                                                   key=f"attr_type_{i}_{j}")
                        with col3:
                            attr_default = st.text_input(f"Default Value", key=f"attr_default_{i}_{j}")
                        
                        attributes.append({
                            'name': attr_name,
                            'type': attr_type,
                            'default': attr_default
                        })
                    
                    shortcodes_config.append({
                        'name': shortcode_name,
                        'description': shortcode_description,
                        'attributes': attributes
                    })
    
    with tab5:
        st.header("📁 Generate Plugin")
        
        if st.button("🚀 Generate WordPress Plugin", type="primary"):
            if not plugin_name or not plugin_slug:
                st.error("Please provide at least Plugin Name and Plugin Slug")
                return
            
            # Collect all configuration
            config = {
                'basic_info': {
                    'name': plugin_name,
                    'slug': plugin_slug,
                    'description': plugin_description,
                    'version': plugin_version,
                    'author_name': author_name,
                    'author_email': author_email,
                    'wp_min_version': wp_min_version,
                    'php_min_version': php_min_version
                },
                'features': {
                    'rest_api': {
                        'enabled': enable_rest_api,
                        'namespace': api_namespace if enable_rest_api else '',
                        'auth_enabled': enable_auth if enable_rest_api else False,
                        'auth_method': auth_method if enable_rest_api else '',
                        'endpoints': endpoints.split('\n') if enable_rest_api and endpoints else []
                    },
                    'admin': {
                        'menu': enable_admin_menu,
                        'settings': enable_settings_page,
                        'user_roles': enable_user_roles,
                        'custom_roles': custom_roles.split('\n') if enable_user_roles and custom_roles else []
                    },
                    'frontend': {
                        'public_pages': enable_public_pages,
                        'widgets': enable_widgets,
                        'blocks': enable_blocks,
                        'block_types': block_types.split('\n') if enable_blocks and block_types else []
                    },
                    'integrations': {
                        'email': enable_email,
                        'cron': enable_cron,
                        'cache': enable_cache,
                        'logs': enable_logs
                    }
                },
                'database': {
                    'enabled': enable_database,
                    'tables': tables_config if enable_database else [],
                    'crud': {
                        'enabled': enable_crud if enable_database else False,
                        'features': crud_features if enable_database and enable_crud else []
                    }
                },
                'dashboard': {
                    'enabled': enable_dashboard,
                    'components': dashboard_components if enable_dashboard else [],
                    'charts': chart_types if enable_dashboard and "Charts" in dashboard_components else [],
                    'export': {
                        'enabled': enable_export if enable_dashboard and "Data Tables" in dashboard_components else False,
                        'formats': export_formats if enable_dashboard and "Data Tables" in dashboard_components and enable_export else []
                    },
                    'table_features': {
                        'filters': enable_filters if enable_dashboard and "Data Tables" in dashboard_components else False,
                        'sorting': enable_sorting if enable_dashboard and "Data Tables" in dashboard_components else False
                    }
                },
                'shortcodes': {
                    'enabled': enable_shortcodes,
                    'shortcodes': shortcodes_config if enable_shortcodes else []
                }
            }
            
            # Generate plugin
            with st.spinner("Generating your WordPress plugin..."):
                try:
                    generator = PluginGenerator(config)
                    plugin_path = generator.generate()
                    
                    st.success("✅ Plugin generated successfully!")
                    
                    # Provide download link
                    with open(plugin_path, 'rb') as f:
                        st.download_button(
                            label="📥 Download Plugin ZIP",
                            data=f.read(),
                            file_name=f"{plugin_slug}.zip",
                            mime="application/zip"
                        )
                    
                    # Show plugin structure
                    st.subheader("📂 Plugin Structure")
                    st.code(generator.get_structure_preview(), language="text")
                    
                except Exception as e:
                    st.error(f"❌ Error generating plugin: {str(e)}")

if __name__ == "__main__":
    main()

