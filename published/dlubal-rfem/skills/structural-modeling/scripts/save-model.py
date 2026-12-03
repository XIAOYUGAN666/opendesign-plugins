# Set the confirmed native .rf6 path and supply the explicit current model_guid.
target_path = ""
pairing_comment = ""

if not target_path.lower().endswith(".rf6"):
    raise ValueError("Set the confirmed RFEM .rf6 target path.")
if pairing_comment and app.get_base_data().main.comment != pairing_comment:
    raise ValueError("The active RFEM target does not match the paired model.")

app.save_model(path=target_path, results=False, fe_mesh=False, printout_reports=False)
print("Save request completed. Reopen the file and verify its identity and object fields.")
