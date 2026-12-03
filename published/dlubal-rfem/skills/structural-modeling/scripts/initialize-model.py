# Set the model name and optional stable identity agreed in the current project.
model_name = ""
identity_comment = ""

if not model_name.strip():
    raise ValueError("Set the confirmed new model name.")

app.create_model(name=model_name)
base = app.get_base_data()
expected = rfem.BaseData.GeneralSettings.GLOBAL_AXES_ORIENTATION_ZUP
base.general_settings.global_axes_orientation = expected
if identity_comment:
    base.main.comment = identity_comment
app.set_base_data(base_data=base)
stored = app.get_base_data()
if stored.general_settings.global_axes_orientation != expected:
    raise RuntimeError("The new model did not retain global Z up.")
if identity_comment and stored.main.comment != identity_comment:
    raise RuntimeError("The new model did not retain its project identity.")
print("Global Z is up. No model objects have been written.")
