import sys, pathlib
project_root = pathlib.Path(r"C:/Users/anadh/Development/indian-ott-tracker")
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from app.config.settings import Settings
from sqlalchemy.engine import make_url

settings = Settings(_env_file=r"C:\\Users\\anadh\\Development\\indian-ott-tracker\.env")
# Load DATABASE_URL
env_path = project_root / '.env'
db_url = None
with env_path.open() as f:
    for line in f:
        if line.startswith('DATABASE_URL='):
            db_url = line.strip().split('=',1)[1]
            break
if not db_url:
    db_url = settings.DATABASE_URL
original_url = make_url(db_url)
host_url = original_url.set(host='127.0.0.1', port=5433)
engine = create_engine(host_url, future=True, echo=False, connect_args={'connect_timeout':5})

from app.models.movie import Movie
with Session(engine) as session:
    movie = session.execute(select(Movie).where(Movie.id==12301)).scalar_one_or_none()
    if not movie:
        print('Movie not found')
        sys.exit(0)
    print('Movie ID:', movie.id)
    print('Title:', getattr(movie,'title',None))
    print('poster_path:', getattr(movie,'poster_path',None))
    print('backdrop_path:', getattr(movie,'backdrop_path',None))
    imgs = getattr(movie,'images',[])
    print('Images count:', len(imgs))
    for i, img in enumerate(imgs[:15]):
        print(f'Img {i}: type={getattr(img,"type",None)} is_primary={getattr(img,"is_primary",None)} local_path={getattr(img,"local_path",None)}')
