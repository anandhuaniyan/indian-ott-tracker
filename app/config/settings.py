from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    APP_NAME: str = "Indian OTT Tracker"

    ENVIRONMENT: str = "development"
    SERIES_ENABLED: bool = False
    SERIES_ACCOUNT_ENABLED: bool = False
    SERIES_INGESTION_ENABLED: bool = False
    SERIES_SCHEDULES_ENABLED: bool = False
    SERIES_SOURCE_RIGHTS_REFERENCE: str = ""
    SERIES_AVAILABILITY_ENABLED: bool = False
    SERIES_AVAILABILITY_RIGHTS_REFERENCE: str = ""
    SERIES_IMPORT_BATCH_SIZE: int = Field(default=3, ge=1, le=10)
    SERIES_IMPORT_SEASONS: int = Field(default=2, ge=1, le=6)
    SERIES_SOURCE_DAILY_REQUESTS: int = Field(default=100, ge=1, le=1000)

    DATABASE_URL: str = "postgresql+psycopg://ott_user:ott_password@localhost:5433/ott_tracker"
    REDIS_URL: str = "redis://localhost:6380/0"
    # Optional room audio traversal. TURN uses short-lived REST credentials;
    # never put the shared secret in a browser environment variable.
    VOICE_STUN_URLS: str = ""
    VOICE_TURN_URLS: str = ""
    VOICE_TURN_SECRET: str = ""

    TMDB_API_KEY: str = ""
    TMDB_ACCESS_TOKEN: str = ""
    YOUTUBE_API_KEY: str = ""
    YOUTUBE_SEARCH_DAILY_LIMIT: int = 90
    IMDB_RATING_PROVIDER: str = ""
    IMDB_RATING_API_URL: str = ""
    IMDB_RATING_API_KEY: str = ""
    OMDB_API_KEYS: str = ""  # Comma-separated pool of valid OMDb API keys
    IMDB_RATING_REFRESH_ENABLED: bool = False
    METADATA_BACKFILL_BATCH_SIZE: int = 100
    PERSON_BACKFILL_BATCH_SIZE: int = 100
    IMAGE_BACKFILL_BATCH_SIZE: int = 100
    TRAILER_BACKFILL_BATCH_SIZE: int = 50
    TRAILER_REFRESH_DAYS: int = 90
    IMDB_ID_BACKFILL_BATCH_SIZE: int = 25
    IMDB_BACKFILL_BATCH_SIZE: int = 50
    IMDB_BACKFILL_DELAY_SECONDS: float = 0.1
    OTT_BACKFILL_BATCH_SIZE: int = 200
    BACKFILL_MAX_ATTEMPTS: int = 3
    ON_DEMAND_REPAIR_COOLDOWN_HOURS: int = 12

    SECRET_KEY: str = "change-me-in-production"

    LOG_LEVEL: str = "INFO"

    MEDIA_ROOT: str = "media"
    REPORT_ISSUE_UPLOAD_ROOT: str = "private_uploads/report_issues"
    FRONTEND_ORIGINS: str = "http://localhost:5173,http://localhost:3000"
    ADMIN_API_KEY: str = ""
    ADMIN_SESSION_SECRET: str = ""
    ADMIN_PASSWORD_HASH: str = ""
    SITE_URL: str = "http://localhost:5173"
    SITE_TIMEZONE: str = "Asia/Singapore"
    MOVIE_DISCOVERY_REGULAR_PAST_DAYS: int = 60
    MOVIE_DISCOVERY_REGULAR_FUTURE_DAYS: int = 365
    MOVIE_DISCOVERY_WEEKLY_PAST_DAYS: int = 365
    MOVIE_DISCOVERY_WEEKLY_FUTURE_DAYS: int = 365
    MOVIE_DISCOVERY_MAX_PAGES_PER_LANGUAGE: int = 50
    MOVIE_DISCOVERY_REGULAR_PAGES_PER_YEAR: int = 2
    # Disabled until the first monitored production batch is approved.
    MOVIE_RECONCILIATION_ENABLED: bool = False
    MOVIE_RECONCILIATION_INTERVAL_SECONDS: int = Field(21600, ge=3600)
    MOVIE_RECONCILIATION_BATCH_SIZE: int = Field(40, ge=1, le=200)
    MOVIE_RECONCILIATION_MAX_REQUESTS: int = Field(100, ge=1, le=500)
    MOVIE_RECONCILIATION_PAGES_PER_LANGUAGE: int = Field(1, ge=1, le=5)
    MOVIE_RECONCILIATION_RECHECK_DAYS: int = Field(7, ge=1, le=90)
    MOVIE_RECONCILIATION_LOOKBACK_DAYS: int = Field(7, ge=1, le=14)
    MOVIE_RECONCILIATION_REQUEST_DELAY: float = Field(0.5, ge=0.25, le=5)
    MOVIE_RECONCILIATION_EXPORT_ENABLED: bool = True
    MOVIE_RECONCILIATION_EXPORT_MAX_BYTES: int = Field(67108864, ge=1048576, le=134217728)
    MOVIE_RECONCILIATION_EXPORT_MAX_EXPANDED_BYTES: int = Field(314572800, ge=1048576, le=536870912)
    MOVIE_RECONCILIATION_MAX_IMPORTS: int = Field(5, ge=0, le=20)
    GOOGLE_ANALYTICS_ID: str = ""
    GOOGLE_SITE_VERIFICATION: str = ""
    ADSENSE_PUBLISHER_ID: str = ""
    SITE_CONTACT_EMAIL: str = ""
    ADMIN_NOTIFICATION_EMAIL: str = ""
    OTT_RESEARCH_PROVIDER: str = ""
    OTT_SEARCH_API_URL: str = ""
    OTT_SEARCH_API_KEY: str = ""
    GOOGLE_SEARCH_API_KEY: str = ""
    GOOGLE_SEARCH_ENGINE_ID: str = ""
    OTT_CONFIRMATION_THRESHOLD: float = 85.0
    OTT_RESEARCH_MIN_DAYS_AFTER_THEATRICAL_RELEASE: int = 7
    OTT_RESEARCH_HIGH_PRIORITY_DAYS: int = 90
    OTT_RESEARCH_MEDIUM_PRIORITY_DAYS: int = 180
    OTT_RESEARCH_AUTO_MAX_AGE_DAYS: int = 365
    OTT_RESEARCH_MIN_YEAR: int = 2000
    OTT_DAILY_RESEARCH_MOVIE_LIMIT: int = 10
    OTTPLAY_ENABLED: bool = False
    OTTPLAY_ADAPTER_URL: str = ""
    OTTPLAY_API_KEY: str = ""
    JUSTWATCH_ENABLED: bool = False
    JUSTWATCH_ADAPTER_URL: str = ""
    JUSTWATCH_API_KEY: str = ""
    OTT_SOURCE_SYNC_BATCH_SIZE: int = 500
    STREAMING_AVAILABILITY_ENABLED: bool = False
    STREAMING_AVAILABILITY_API_KEY: str = ""
    STREAMING_AVAILABILITY_BASE_URL: str = "https://api.movieofthenight.com/v4"
    STREAMING_AVAILABILITY_DAILY_LIMIT: int = 100
    STREAMING_AVAILABILITY_MONTHLY_LIMIT: int = 1000
    WATCHMODE_ENABLED: bool = False
    WATCHMODE_API_KEY: str = ""
    WATCHMODE_BASE_URL: str = "https://api.watchmode.com/v1"
    WATCHMODE_DAILY_LIMIT: int = 100
    WATCHMODE_MONTHLY_LIMIT: int = 2500
    TMDB_OTT_DAILY_LIMIT: int = 1000
    OTT_OBSERVATION_BATCH_SIZE: int = 50
    OTT_PROVIDER_FAILURE_THRESHOLD: int = 3
    OTT_PROVIDER_CIRCUIT_MINUTES: int = 30
    OTT_CACHE_UPCOMING_HOURS: int = 12
    OTT_CACHE_RECENT_HOURS: int = 48
    OTT_CACHE_HISTORICAL_DAYS: int = 30
    OTT_GOLD_SET_SIZE_PER_LANGUAGE: int = 20
    OTT_INTELLIGENCE_AUTO_PUBLICATION_ENABLED: bool = False
    TAVILY_API_KEY: str = ""
    TAVILY_MONTHLY_APP_BUDGET: int = 800
    TAVILY_MAX_QUERIES_PER_MOVIE: int = 3
    AI_RESEARCH_ENABLED: bool = False
    AI_RESEARCH_PROVIDER: str = ""
    AI_RESEARCH_MODEL: str = ""
    AI_RESEARCH_API_URL: str = ""
    AI_RESEARCH_API_KEY: str = ""
    AI_RESEARCH_FALLBACK_PROVIDER: str = ""
    AI_RESEARCH_FALLBACK_MODEL: str = ""
    AI_RESEARCH_FALLBACK_API_URL: str = ""
    AI_RESEARCH_FALLBACK_API_KEY: str = ""
    AI_RESEARCH_MOVIES_PER_RUN: int = 10
    AI_RESEARCH_CALLS_PER_MOVIE: int = 2
    AI_RESEARCH_DAILY_CALL_LIMIT: int = 20
    AI_RESEARCH_CONCURRENCY: int = 1
    AI_RESEARCH_MAX_RETRIES: int = 1
    AI_RESEARCH_DISCORD_ENABLED: bool = False
    AI_RESEARCH_DISCORD_WEBHOOK_URL: str = ""
    AI_RESEARCH_DISCORD_TIMEOUT_SECONDS: float = 5.0
    DISCORD_WEBHOOK_URL: str = ""
    DISCORD_BOT_ENDPOINT: str = ""
    DISCORD_BOT_SHARED_SECRET: str = ""
    DISCORD_MAINTENANCE_SHARED_SECRET: str = ""
    DISCORD_MAINTENANCE_ADMIN_IDS: str = ""
    DISCORD_MAINTENANCE_GUILD_ID: str = ""
    CLOUDFLARE_API_TOKEN: str = ""
    CLOUDFLARE_ACCOUNT_ID: str = ""
    CLOUDFLARE_ZONE_ID: str = ""
    CLOUDFLARE_MAINTENANCE_WORKER: str = "otttracker-maintenance"
    CLOUDFLARE_MAINTENANCE_ROUTES: str = "otttracker.in/*,www.otttracker.in/*"
    CLOUDFLARE_API_BASE_URL: str = "https://api.cloudflare.com/client/v4"
    CLOUDFLARE_ROUTE_TIMEOUT_SECONDS: float = 10.0
    CLOUDFLARE_MAINTENANCE_LOCK_SECONDS: int = 30
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = ""
    SMTP_USE_TLS: bool = True

    # Private Support / Contributions. Never expose Discord secrets or banking
    # details through Vite; only explicitly public PayNow display data is returned by /support/config.
    PAYNOW_QR_URL: str = "/donations/paynow-qr.png"
    PAYNOW_INSTRUCTIONS: str = "Open your banking app, scan the QR and enter the amount you would like to donate."
    PAYNOW_RECIPIENT_LABEL: str = ""
    SUPPORT_DISCORD_SHARED_SECRET: str = ""
    SUPPORT_DISCORD_ADMIN_IDS: str = ""
    SUPPORT_DISCORD_ADMIN_ROLE_IDS: str = ""

    # Pinterest API
    PINTEREST_API_ENV: str = "production"
    PINTEREST_SANDBOX_ACCESS_TOKEN: str = ""
    PINTEREST_APP_ID: str = ""
    PINTEREST_APP_SECRET: str = ""
    PINTEREST_REDIRECT_URI: str = "https://otttracker.in/api/v1/integrations/pinterest/callback"
    PINTEREST_ACCESS_TOKEN: str = ""
    PINTEREST_REFRESH_TOKEN: str = ""
    PINTEREST_ENABLED: bool = False
    
    # Meta / Instagram API
    META_APP_ID: str = ""
    META_APP_SECRET: str = ""
    META_REDIRECT_URI: str = "https://otttracker.in/api/v1/instagram/callback"
    META_FACEBOOK_PAGE_ID: str = ""
    META_EXPECTED_INSTAGRAM_ACCOUNT_ID: str = ""
    META_GRAPH_API_VERSION: str = "v26.0"
    META_ENABLED: bool = False

    model_config = SettingsConfigDict(
        env_file=(".env", ".env.local"),
        extra="ignore",
    )


settings = Settings()
