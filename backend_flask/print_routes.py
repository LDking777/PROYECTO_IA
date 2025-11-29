from backend_flask import create_app
app = create_app()
for r in sorted(app.url_map.iter_rules(), key=lambda x: x.rule):
    methods = ','.join(sorted(r.methods))
    print(f"{r.rule} -> {r.endpoint} [{methods}]")
