"""
Constants for Project Sentinel.

System-wide configuration values and limits.
"""

# Default country for news monitoring
DEFAULT_COUNTRY = "ng"  # Nigeria

# Pagination defaults
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# API request limits
MAX_KEYWORDS_PER_QUERY = 10
MAX_HASHTAGS_PER_QUERY = 10
MAX_SIGNALS_PER_SESSION = 50

# Content limits
MAX_KEYWORD_LENGTH = 100
MAX_HASHTAG_LENGTH = 100
MAX_POST_CONTENT_LENGTH = 10000
MAX_ARTICLE_CONTENT_LENGTH = 50000

# Flow execution limits
FLOW_STEP_TIMEOUT_SECONDS = 600  # 10 minutes
MAX_RETRIES_PER_STEP = 3
MAX_CONCURRENT_FLOWS = 5

# Social listening defaults
DEFAULT_POSTS_PER_KEYWORD = 50
MAX_POSTS_PER_KEYWORD = 200

# Analysis defaults
DEFAULT_TOP_KEYWORDS = 20
DEFAULT_TOP_HASHTAGS = 10
DEFAULT_TOP_NARRATIVES = 5

# Enrichment defaults
MAX_THREAD_REPLIES = 100
MAX_PROFILES_PER_SESSION = 20

# Cache TTLs (in seconds)
NEWS_CACHE_TTL = 300  # 5 minutes
SOCIAL_CACHE_TTL = 60  # 1 minute

# Rate limiting
API_RATE_LIMIT_PER_MINUTE = 60

# Logging
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
