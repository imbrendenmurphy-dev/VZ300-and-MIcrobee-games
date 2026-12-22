"""From the loader to the title page: a key ends the film that plays first."""
BOOT = ['sym build/fe.sym', 'sym build/film.sym', 'sym build/glide.sym', 'until bootfilm 4000', 'until ktail 200', 'frames 6', 'down Z', 'until film_end 60', 'until title_page 100', 'up Z', 'frames 20']
