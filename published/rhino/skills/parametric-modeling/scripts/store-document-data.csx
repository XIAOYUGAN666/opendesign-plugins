// Fill from the current Rhino document, checked previous value, and verified GH output.
uint documentSerial = 0;
string key = "";
string expectedValue = null;
string newValue = "";

if (documentSerial == 0 || doc.RuntimeSerialNumber != documentSerial)
    throw new InvalidOperationException("The active Rhino document changed.");
if (string.IsNullOrWhiteSpace(key) || string.IsNullOrEmpty(newValue))
    throw new ArgumentException("Provide a document key and the verified value.");

var stored = doc.Strings.GetValue(key);
if (stored != newValue)
{
    if (stored != expectedValue)
        throw new InvalidOperationException("The saved value changed. Read it before retrying.");
    doc.Strings.SetString(key, newValue);
}
if (doc.Strings.GetValue(key) != newValue)
    throw new InvalidOperationException("The document data could not be verified.");

output.AppendLine($"key={key} length={newValue.Length}");
