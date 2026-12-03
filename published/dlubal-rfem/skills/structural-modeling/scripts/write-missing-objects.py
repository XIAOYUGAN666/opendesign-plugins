# Set the verified pairing value and one dependency-ordered batch.
# Rows are (numeric RFEM object type enum, SDK category, SDK message type, number, fields).
pairing_comment = ""
objects = []

if not pairing_comment or app.get_base_data().main.comment != pairing_comment:
    raise ValueError("The RFEM model is not the verified project target.")
if not objects or len(objects) > 100:
    raise ValueError("Set one to 100 verified objects in dependency order.")

prepared = []
expected = set()
for object_type, category, kind, number, fields in objects:
    key = (object_type, number, fields.get("load_case", 0))
    if number < 1 or key in expected or "no" in fields:
        raise ValueError("The batch has an invalid or duplicate object number.")
    message = getattr(getattr(rfem, category), kind)
    prepared.append(message(no=number, **fields))
    expected.add(key)

before = {(row.object_type, row.no, row.parent_no) for row in app.get_object_id_list().object_id}
if before.intersection(expected):
    raise ValueError("Some objects already exist. Read them back and submit only missing objects.")

app.create_object_list(prepared, skip_invalid_attributes=False)
after = {(row.object_type, row.no, row.parent_no) for row in app.get_object_id_list().object_id}
if not expected.issubset(after):
    raise RuntimeError("Some objects could not be read back. Inspect the retained state before retrying.")
print("Created and located", len(prepared), "objects. Verify their actual fields before saving.")
