// Fill from the verified target and the current handoff request.
uint documentSerial = 0;
string key = "";
int offset = 0;
int pageSize = 8000;

if (documentSerial == 0 || doc.RuntimeSerialNumber != documentSerial)
    throw new InvalidOperationException("The active Rhino document changed.");
if (string.IsNullOrWhiteSpace(key) || offset < 0 || pageSize < 1 || pageSize > 12000)
    throw new ArgumentException("Provide the exact key and a bounded page.");

var value = doc.Strings.GetValue(key);
if (value == null || offset > value.Length)
    throw new InvalidOperationException("The requested document data or offset is missing.");

int count = Math.Min(pageSize, value.Length - offset);
output.AppendLine($"length={value.Length} offset={offset} next={offset + count}");
output.Append(value.Substring(offset, count));
