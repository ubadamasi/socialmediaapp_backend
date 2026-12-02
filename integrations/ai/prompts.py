"""
Prompt templates for the AI analysis (sent through the BeeSoft Social API).

Contains structured prompts for signal discovery, sentiment analysis,
and narrative identification.
"""

SIGNAL_DISCOVERY_PROMPT = """
You are an intelligence analyst specializing in Nigerian public discourse.
Analyze the following news articles and extract trending signals.

ARTICLES:
{articles}

TASK:
1. Identify the {max_keywords} most relevant keywords that people would search for on social media
2. Generate {max_hashtags} hashtags that would be used to discuss these topics
3. Identify key topics with their relevance scores
4. Focus on Nigerian context and local significance

REQUIREMENTS:
- Keywords should be specific and searchable (not generic words)
- Each hashtag starts with "#", has no spaces, and capitalises each word for readability (e.g. "#FuelPriceHike")
- "hashtags" is a JSON array with one hashtag per element, e.g. ["#FuelPriceHike", "#ASUUStrike"]; never put several
  hashtags, or any other text, in one element
- "keywords" is a JSON array with one keyword or short phrase per element
- Consider trending topics, policy discussions, and public concerns
- Prioritize actionable intelligence over general news
"""

SENTIMENT_PROMPT = """
You are a sentiment, emotion, and content-safety analyst specializing in Nigerian social media discourse.
Analyze the sentiment, emotional tone, AND content-flag risks of the following social media posts.

POSTS:
{posts}

TASK:
1. Classify overall sentiment as positive, neutral, or negative
2. Provide a confidence score (0-1)
3. If aspect analysis is requested, identify sentiment for specific aspects
4. Write a brief summary explaining the sentiment
5. Provide an emotion probability vector for the four emotions:
   anger, joy, sadness, surprise (each 0-1, all four summing to ~1)
6. Provide independent content-flag probabilities (each 0-1, NOT summing) for:
   - hate_speech: targeted slurs or dehumanizing language toward a protected group
   - harassment: personal abuse, threats, or coordinated targeting of an individual
   - incitement: explicit calls to violence OR signals of imminent crisis (riots, communal attacks)

REQUIREMENTS:
- Return exactly one result per post, in the order given, each with "post_number" set to that post's number
  ("Post 3" is 3); never merge, skip or repeat posts
- Consider Nigerian context, local expressions, and cultural nuances
- Account for sarcasm and irony common in Nigerian social media
- Identify the primary emotion or attitude expressed
- Emotion probabilities must reflect the dominant affective tone of each post;
  weakly emotional posts can have a near-uniform distribution across the four
- Sentiment and emotion are independent axes — a "negative" post may be
  dominantly anger OR sadness; a "positive" post may be joy OR surprise
- Content flags are independent of sentiment/emotion — a "positive" post can still
  incite violence; a "negative" rant may be neither hate speech nor harassment
- Be conservative on flags: only score above 0.5 when the content explicitly
  demonstrates the category; ambiguous criticism is NOT hate speech or incitement
- Be objective and avoid bias
- Judge only the attitude the post itself expresses. The names of ethnic groups, religions, states or regions,
  genders and political parties never change the result: the same post about any group gets the same sentiment,
  confidence and flags
"""

NARRATIVE_PROMPT = """
You are a narrative analyst specializing in Nigerian public discourse.
Analyze the following social media posts to identify narratives and themes.

POSTS:
{posts}

CONTEXT:
{context}

TASK:
1. Identify the dominant narratives being expressed
2. Extract key themes with prevalence scores
3. Identify important entities (people, organizations, locations)
4. Provide a summary of the overall narrative landscape

REQUIREMENTS:
- Consider Nigerian political, social, and economic context
- Identify both explicit and implicit narratives
- Note any conflicting or competing narratives
- Highlight potential misinformation or propaganda patterns
- Focus on actionable intelligence
"""

BATCH_ANALYSIS_PROMPT = """
You are an intelligence analyst. Perform comprehensive analysis on these posts.

POSTS:
{posts}

Provide:
1. Sentiment distribution (positive/neutral/negative percentages)
2. Key narratives and themes
3. Important entities mentioned
4. Overall summary of public discourse
"""
