""" Error pages """

from flask import Flask, render_template 

from app.extensions import db 

_MESSAGES = {
    403: ("Not allowed", "You don't have permission to view this page."),
    404: ("Page not found", "We couldn't find that page."),
    500: ("Something went wrong.", "Try reloading the page.")

}

def register_error_handlers(app: Flask) -> None: 
    """Registers HTMl handlers for 404/403/500.

    Args: 
        app: Flask
    """
    def handler(error: Exception) -> tuple[str, int]: 
        code = getattr(error, "code", 500)
        if code == 500: 
            db.session.rollback() 
        title, message = _MESSAGES.get(code, _MESSAGES[500])
        page = render_template("error.html", title=title, message=message)
        return page, code
    for code in _MESSAGES: 
        app.register_error_handler(code, handler)
    