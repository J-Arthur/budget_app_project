import platform

def bind_mousewheel(widget, target):
    os_name = platform.system()

    if os_name == 'Windows':
        widget.bind_all("<MouseWheel>", lambda e: target.yview_scroll(int(-1*(e.delta/120)), "units"))
    elif os_name == 'Darwin':  # macOS
        widget.bind_all("<MouseWheel>", lambda e: target.yview_scroll(int(-1*(e.delta)), "units"))
    else:  # Linux
        widget.bind_all("<Button-4>", lambda e: target.yview_scroll(-1, "units"))
        widget.bind_all("<Button-5>", lambda e: target.yview_scroll(1, "units"))
