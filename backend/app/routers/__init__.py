from . import ai_config, events, jobs, pinyin, session, settings

ALL = [session.router, jobs.router, settings.router, ai_config.router, events.router, pinyin.router]