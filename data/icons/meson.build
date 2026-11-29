application_id = 'io.github.nsider99.Cadence'

scalable_dir = 'hicolor' / 'scalable' / 'apps'
install_data(
  scalable_dir / ('@0@.svg').format(application_id),
  install_dir: get_option('datadir') / 'icons' / scalable_dir
)

symbolic_dir = 'hicolor' / 'symbolic' / 'apps'
install_data(
  symbolic_dir / ('@0@-symbolic.svg').format(application_id),
  install_dir: get_option('datadir') / 'icons' / symbolic_dir
)

icon_sizes = ['128x128', '256x256', '512x512']
foreach size : icon_sizes
  raster_dir = 'hicolor' / size / 'apps'
  install_data(
    raster_dir / ('@0@.png').format(application_id),
    install_dir: get_option('datadir') / 'icons' / raster_dir
  )
endforeach
