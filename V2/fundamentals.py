import platform

def bind_mousewheel(widget):
    def on_mousewheel(event):
        widget.yview_scroll(int(-1 * (event.delta / 120)), "units")

    widget.bind("<Enter>", lambda e: widget.bind_all("<MouseWheel>", on_mousewheel))
    widget.bind("<Leave>", lambda e: widget.unbind_all("<MouseWheel>"))