# -- Project information -----------------------------------------------------
project = 'MailTrigger'
author = 'Nuwa'
release = '1.7.0'

# -- General configuration ---------------------------------------------------
extensions = [
    'sphinx.ext.autodoc',  # For automatic API documentation generation
    'sphinx.ext.napoleon', # To support Google and NumPy docstring formats
    'sphinx.ext.viewcode', # Adds links to the source code
]

# Set the master doc to index (entry point of the documentation)
master_doc = 'index'

# Add any paths that contain templates here, relative to this directory.
templates_path = ['_templates']

# List of patterns, relative to source directory, that match files and directories to ignore when looking for source files.
exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

# -- Options for HTML output -------------------------------------------------
html_theme = 'sphinx_book_theme'

# Customize the theme options to control the sidebar behavior
html_theme_options = {
    'logo_link': '/',               # Link logo to home
    'show_nav_level': 2,            # Controls the levels of navigation shown
    'home_page_in_toc': True,       # Include home page in the table of contents
    'show_navbar_depth': 4,         # Show two levels of navigation expanded
    'max_navbar_depth': 6,          # Allow a maximum of 4 levels in the sidebar
    'collapse_navigation': False,   # The default value is False, which allows the navbar to be expanded.
    "show_toc_level": 2,
}

# Define sidebars for the documentation
html_sidebars = {
    '**': [
        'navbar-logo.html',    # Shows logo and project title
        'icon-links.html',     # Adds icon links (for example, to social media or GitHub)
        'search-button-field.html',  # Adds a search bar to the sidebar
        'sbt-sidebar-nav.html', # Displays the table of contents (navigation)
    ]
}

# Logo and favicon (optional)
html_logo = 'static/logo.png'   # If you have a logo image
html_favicon = 'static/logo.png'

# Add any paths that contain custom static files (such as style sheets) here, relative to this directory.
html_static_path = ['static']
html_extra_path = ['images']

# -- Options for toctree and table of contents -------------------------------

# Control the depth of the table of contents
tocdepth = 2

# Add a default role for easier references (optional)
default_role = 'code'

# Add additional CSS or JS if needed (optional)
html_css_files = [
    'custom.css',
]

# -- Options for LaTeX output (optional, for PDF builds) ---------------------
latex_elements = {
    'preamble': r'\usepackage{amsmath}',
}

html_baseurl = "https://www.mailtrigger.net/doc/"

html_js_files = [
    ("https://traffic.nuwainfo.com/script.js",
     {"async": "async", "data-website-id": "e4400483-ed2c-4a8a-a351-899295fbf28c"})
]
