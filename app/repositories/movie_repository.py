from datetime import date

from sqlalchemy import desc
from sqlalchemy.orm import Session, selectinload

from app.models.genre import Genre
from app.models.language import Language
from app.models.movie import Movie
from app.services.languages import INDIAN_LANGUAGE_CODES, normalize_language_code


class MovieRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_tmdb_id(
        self,
        tmdb_id: int,
    ):

        return (
            self.db.query(Movie)
            .filter(
                Movie.tmdb_id == tmdb_id
            )
            .first()
        )

    def create(
        self,
        movie: Movie,
    ):

        self.db.add(movie)

    def save(self):

        self.db.commit()

    def count(
        self,
        language=None,
        genre=None,
        year=None,
    ):

        query = self.db.query(Movie).filter(Movie.safety_public_visibility == "FULL")

        if language:
            norm_lang = normalize_language_code(language)
            if norm_lang in ("indian", "india", "in"):
                query = query.filter(Movie.original_language.in_(INDIAN_LANGUAGE_CODES))
            elif norm_lang not in ("all", ""):
                query = query.filter(Movie.original_language == norm_lang)

        if genre:

            query = (
                query
                .join(Movie.genres)
                .filter(
                    Genre.slug == genre
                )
            )

        if year:

            start_date = date(year, 1, 1)
            end_date = date(year, 12, 31)

            query = query.filter(
                Movie.release_date.between(
                    start_date,
                    end_date,
                )
            )

        return query.count()

    def get_all(
        self,
        page: int = 1,
        page_size: int = 20,
        language=None,
        genre=None,
        year=None,
        sort="latest",
    ):

        query = self.db.query(Movie).filter(Movie.safety_public_visibility == "FULL")

        if language:
            norm_lang = normalize_language_code(language)
            if norm_lang in ("indian", "india", "in"):
                query = query.filter(Movie.original_language.in_(INDIAN_LANGUAGE_CODES))
            elif norm_lang not in ("all", ""):
                query = query.filter(Movie.original_language == norm_lang)

        if genre:

            query = (
                query
                .join(Movie.genres)
                .filter(
                    Genre.slug == genre
                )
            )

        if year:

            start_date = date(year, 1, 1)
            end_date = date(year, 12, 31)

            query = query.filter(
                Movie.release_date.between(
                    start_date,
                    end_date,
                )
            )

        if sort == "rating":

            query = query.order_by(
                desc(Movie.vote_average)
            )

        elif sort == "popular":

            query = query.order_by(
                desc(Movie.popularity)
            )

        else:

            query = query.order_by(
                desc(Movie.release_date)
            )

        return (
            query
            .options(
                selectinload(Movie.genres),
                selectinload(Movie.languages),
                selectinload(Movie.ott_availabilities),
            )
            .offset(
                (page - 1) * page_size
            )
            .limit(
                page_size
            )
            .all()
        )

    def get_by_id(
        self,
        movie_id: int,
    ):

        return (
            self.db.query(Movie)
            .options(
                selectinload(Movie.genres),
                selectinload(Movie.languages),
                selectinload(Movie.ott_availabilities),
            )
            .filter(
                Movie.id == movie_id,
                Movie.safety_public_visibility != "HIDDEN",
            )
            .first()
        )

    def search(
        self,
        query: str,
    ):

        return (
            self.db.query(Movie)
            .options(
                selectinload(Movie.genres),
                selectinload(Movie.languages),
                selectinload(Movie.ott_availabilities),
            )
            .filter(
                Movie.safety_public_visibility == "FULL",
                Movie.title.ilike(
                    f"%{query}%"
                )
            )
            .limit(50)
            .all()
        )

    def update_from_tmdb(
        self,
        movie: Movie,
        item: dict,
    ):

        movie.title = item["title"]
        movie.original_title = item.get(
            "original_title"
        )
        movie.overview = item.get(
            "overview"
        )
        movie.release_date = item.get(
            "release_date"
        ) or None

        movie.poster_path = item.get(
            "poster_path"
        )

        movie.backdrop_path = item.get(
            "backdrop_path"
        )

        movie.popularity = item.get(
            "popularity"
        )

        movie.vote_average = item.get(
            "vote_average"
        )

        movie.vote_count = item.get(
            "vote_count"
        )

        movie.original_language = normalize_language_code(
            item.get("original_language")
        )

        movie.adult = item.get(
            "adult",
            False
        )
