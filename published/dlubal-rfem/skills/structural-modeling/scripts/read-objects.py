# Use the exact current model_guid in run_rfem_script and populate these selectors.
# Each row is (category, SDK message type, object number, parent fields, output fields).
selectors = []

if not selectors or len(selectors) > 100:
    raise ValueError("Set one to 100 verified object selectors.")

requested = []
for category, kind, number, parent_fields, fields in selectors:
    message = getattr(getattr(rfem, category), kind)
    requested.append(message(no=number, **parent_fields))

rows = app.get_object_list(requested)
if len(rows) != len(selectors):
    raise RuntimeError("The readback returned an unexpected number of rows.")

for row, request, selector in zip(rows, requested, selectors):
    _, kind, number, parent_fields, fields = selector
    if type(row) is not type(request) or row.no != number:
        raise RuntimeError("The returned object identity does not match the selector.")
    if any(getattr(row, key) != value for key, value in parent_fields.items()):
        raise RuntimeError("The returned object belongs to a different parent.")
    print(kind, number, [(field, str(getattr(row, field))) for field in fields])
