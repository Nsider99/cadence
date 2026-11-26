pkgdatadir = get_option('prefix') / get_option('datadir') / meson.project_name()
moduledir = pkgdatadir / 'cadence'
gnome = import('gnome')

gnome.compile_resources('cadence',
  'cadence.gresource.xml',
  gresource_bundle: true,
  install: true,
  install_dir: pkgdatadir,
)

python = import('python')

conf = configuration_data()
conf.set('PYTHON', python.find_installation('python3').full_path())
conf.set('VERSION', meson.project_version())
conf.set('localedir', get_option('prefix') / get_option('localedir'))
conf.set('pkgdatadir', pkgdatadir)

configure_file(
  input: 'cadence.in',
  output: 'cadence',
  configuration: conf,
  install: true,
  install_dir: get_option('bindir'),
  install_mode: 'rwxr-xr-x'
)

cadence_sources = [
  '__init__.py',
  'animations.py',
  'engine.py',
  'main.py',
  'tapper.py',
  'window.py',
]

install_data(cadence_sources, install_dir: moduledir)

install_data('style.css', install_dir: moduledir)
