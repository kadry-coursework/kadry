SESSION_KEY = "task_publication_reviews"
MAX_REVIEWS = 8


def remember_review(session, key, form):
    reviews = session.get(SESSION_KEY, {})
    key = str(key)
    reviews.pop(key, None)
    reviews[key] = {name: form[name].value() for name in form.fields}
    session[SESSION_KEY] = dict(list(reviews.items())[-MAX_REVIEWS:])


def get_review(session, key):
    return session.get(SESSION_KEY, {}).get(str(key))


def forget_review(session, key):
    reviews = session.get(SESSION_KEY, {})
    if reviews.pop(str(key), None) is not None:
        session[SESSION_KEY] = reviews
