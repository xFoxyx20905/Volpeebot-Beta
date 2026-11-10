from datetime import datetime
from dotenv import load_dotenv
from atproto import Client
from typing import Optional
import os
import json

load_dotenv()

BSKY_PASSWORD = os.getenv('BSKY_PASSWORD', "No password found")
BSKY_USERNAME = os.getenv("BSKY_USERNAME", "No username found")

def getClientLogin():
    client = Client()
    client.login(BSKY_USERNAME, BSKY_PASSWORD)

    return client

def getPosts(client, loop, handles, old_posts):
    new_posts = {}

    for handle in handles:
        data = client.get_author_feed(actor=handles[handle]["did"], filter="posts_and_author_threads", limit=5)
        feeds = data.feed
        feed_data = []

        for feed in feeds:
            post_type = "repost" if (hasattr(feed, "reason") and feed.reason is not None and feed.reason.py_type == "app.bsky.feed.defs#reasonRepost") else "post"
            feed_data.append((
                feed["post"]["uri"],
                feed["post"]["author"]["handle"],
                post_type
            ))

        if loop.current_loop == 0:
            old_posts[handle] = feed_data
            return old_posts, feed_data

        new_posts = old_posts

    return new_posts, feed_data