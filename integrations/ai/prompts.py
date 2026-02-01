"""
Prompt templates for Gemini AI analysis.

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
- Hashtags should follow social media conventions (no spaces, camelCase for readability)
- Consider trending topics, policy discussions, and public concerns
- Prioritize actionable intelligence over general news
"""

SENTIMENT_PROMPT = """
You are a sentiment analysis expert specializing in Nigerian social media discourse.
Analyze the sentiment of the following social media posts.

POSTS:
{posts}

TASK:
1. Classify overall sentiment as positive, neutral, or negative
2. Provide a confidence score (0-1)
3. If aspect analysis is requested, identify sentiment for specific aspects
4. Write a brief summary explaining the sentiment

REQUIREMENTS:
- Consider Nigerian context, local expressions, and cultural nuances
- Account for sarcasm and irony common in Nigerian social media
- Identify the primary emotion or attitude expressed
- Be objective and avoid bias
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
