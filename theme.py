def _make_btn_style(bg, fg, border, hover, pressed, disabled_bg, disabled_fg):
    return f"""
        QPushButton {{
            background-color: {bg};
            color: {fg};
            border: 1px solid {border};
            border-radius: 8px;
            padding: 12px 10px;
            font-size: 20px;
            font-weight: bold;
            font-family: "Segoe UI";
        }}
        QPushButton:hover {{ background-color: {hover}; }}
        QPushButton:pressed {{ background-color: {pressed}; }}
        QPushButton:disabled {{
            background-color: {disabled_bg};
            color: {disabled_fg};
            border-color: {disabled_bg};
        }}
    """


def get_theme_styles(is_dark: bool) -> dict:
    if is_dark:
        return {
            "window": "background-color: #0f172a; color: #e2e8f0;",
            "title": "color: #e2e8f0;",
            "subtext": "color: #94a3b8;",
            "display": """
                QLabel {
                    background-color: #1e293b;
                    color: #38bdf8;
                    border: 1px solid #334155;
                    border-radius: 14px;
                    padding: 20px 10px;
                }
            """,
            "btn_start": _make_btn_style("#16a34a", "#ffffff", "#15803d", "#22c55e", "#166534", "#1e293b", "#475569"),
            "btn_stop": _make_btn_style("#dc2626", "#ffffff", "#b91c1c", "#ef4444", "#991b1b", "#1e293b", "#475569"),
            "btn_lap": _make_btn_style("#0284c7", "#ffffff", "#0369a1", "#0ea5e9", "#075985", "#1e293b", "#475569"),
            "btn_reset": _make_btn_style("#334155", "#f8fafc", "#475569", "#475569", "#1e293b", "#1e293b", "#475569"),
            "small_btn": """
                QPushButton {
                    background-color: #1e293b;
                    border: 1px solid #475569;
                    border-radius: 5px;
                    padding: 4px 10px;
                    font-size: 11px;
                    color: #e2e8f0;
                }
                QPushButton:hover { background-color: #334155; }
                QPushButton:disabled { color: #64748b; }
            """,
            "list": """
                QListWidget {
                    background-color: #1e293b;
                    color: #f1f5f9;
                    border: 1px solid #334155;
                    border-radius: 8px;
                    padding: 6px;
                }
                QListWidget::item { padding: 3px 6px; }
            """,
            "combo": """
                QComboBox {
                    background-color: #1e293b;
                    border: 1px solid #475569;
                    border-radius: 5px;
                    padding: 3px 8px;
                    font-size: 11px;
                    color: #e2e8f0;
                }
                QComboBox QAbstractItemView {
                    background-color: #1e293b;
                    color: #e2e8f0;
                    selection-background-color: #334155;
                }
            """,
            "best_fg": "#4ade80",
            "worst_fg": "#f87171",
            "normal_fg": "#f1f5f9",
        }
    return {
        "window": "background-color: #f5f7fa; color: #111111;",
        "title": "color: #1e3a5f;",
        "subtext": "color: #64748b;",
        "display": """
            QLabel {
                background-color: #bde7ff;
                color: #000000;
                border: 1px solid #93d5fa;
                border-radius: 14px;
                padding: 20px 10px;
            }
        """,
        "btn_start": _make_btn_style("#16a34a", "#ffffff", "#15803d", "#22c55e", "#166534", "#e2e8f0", "#94a3b8"),
        "btn_stop": _make_btn_style("#dc2626", "#ffffff", "#b91c1c", "#ef4444", "#991b1b", "#e2e8f0", "#94a3b8"),
        "btn_lap": _make_btn_style("#0284c7", "#ffffff", "#0369a1", "#0ea5e9", "#075985", "#e2e8f0", "#94a3b8"),
        "btn_reset": _make_btn_style("#e2e8f0", "#0f172a", "#cbd5e1", "#cbd5e1", "#94a3b8", "#f1f5f9", "#94a3b8"),
        "small_btn": """
            QPushButton {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 5px;
                padding: 4px 10px;
                font-size: 11px;
                color: #334155;
            }
            QPushButton:hover { background-color: #e2e8f0; }
            QPushButton:disabled { color: #94a3b8; }
        """,
        "list": """
            QListWidget {
                background-color: #ffffff;
                color: #000000;
                border: 1px solid #cbd5e1;
                border-radius: 8px;
                padding: 6px;
            }
            QListWidget::item { padding: 3px 6px; }
        """,
        "combo": """
            QComboBox {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 5px;
                padding: 3px 8px;
                font-size: 11px;
                color: #334155;
            }
            QComboBox QAbstractItemView {
                background-color: #ffffff;
                color: #111111;
                selection-background-color: #e2e8f0;
            }
        """,
        "best_fg": "#15803d",
        "worst_fg": "#dc2626",
        "normal_fg": "#111111",
    }
