SESSION_KEY = "task_publication_reviews"
APPLICATION_SESSION_KEY = "task_application_reviews"
MAX_REVIEWS = 8


def _remember(session, session_key, key, data):
    reviews = session.get(session_key, {})
    key = str(key)
    reviews.pop(key, None)
    reviews[key] = data
    session[session_key] = dict(list(reviews.items())[-MAX_REVIEWS:])


def remember_review(session, key, form):
    _remember(session, SESSION_KEY, key, {name: form[name].value() for name in form.fields})


def get_review(session, key):
    return session.get(SESSION_KEY, {}).get(str(key))


def _forget(session, session_key, key):
    reviews = session.get(session_key, {})
    if reviews.pop(str(key), None) is not None:
        session[session_key] = reviews


def forget_review(session, key):
    _forget(session, SESSION_KEY, key)


def remember_application_review(session, key, pk, form):
    data = {"task_pk": pk, "form": {name: form[name].value() for name in form.fields}}
    _remember(session, APPLICATION_SESSION_KEY, key, data)


def get_application_review(session, key, pk):
    review = session.get(APPLICATION_SESSION_KEY, {}).get(str(key))
    if review is None or review["task_pk"] != pk:
        return None
    return review["form"]


def forget_application_review(session, key):
    _forget(session, APPLICATION_SESSION_KEY, key)
