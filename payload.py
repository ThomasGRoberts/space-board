"""Recent Payload Space headlines from its public RSS feed."""

from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from hashlib import md5
import xml.etree.ElementTree as ET

import requests

from logger import Logger


SOURCE = 'payload'
RSS_FEED_URL = 'https://payloadspace.com/feed/'
MAX_AGE_DAYS = 7
logging = Logger.setup_logger(__name__)


def pull_from_payload(already_pushed: list[str]) -> list[dict]:
    """Return recent articles that have not already entered the board queue."""
    items = []
    response = requests.get(RSS_FEED_URL, timeout=20)
    response.raise_for_status()
    root = ET.fromstring(response.content)
    cutoff = datetime.now(timezone.utc) - timedelta(days=MAX_AGE_DAYS)

    for entry in root.findall('./channel/item'):
        title = entry.findtext('title')
        link = entry.findtext('link')
        published = entry.findtext('pubDate')
        if not title or not link or not published:
            continue

        try:
            published_at = parsedate_to_datetime(published)
            if published_at.tzinfo is None:
                published_at = published_at.replace(tzinfo=timezone.utc)
        except (TypeError, ValueError):
            logging.warning('Skipping a Payload article with an invalid publication date: %s', link)
            continue

        if published_at < cutoff:
            continue

        article_id = md5((SOURCE + link.strip()).encode()).hexdigest()
        if article_id in already_pushed:
            continue

        items.append({
            'id': article_id,
            'source': SOURCE,
            'text': title.strip(),
            'source_link': link.strip(),
            'shown': False,
            'type': 'news',
            'fetched_datetime': datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
        })
        already_pushed.append(article_id)

    logging.info('Number of new Payload headlines added to the queue: %s', len(items))
    return items
