""" Error pages """

from flask import Flask, render_template 

from app.extensions import db 

_MESSAGES = {
    403: ("Not allowed", "You don't have permission to view this page."),
    404: ("Page not found", "We couldn't find that page."),
    500: ("Something went wrong.", "Try reloading the page.")

}
