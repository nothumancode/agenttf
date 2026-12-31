"""The family and style roster shared by all builds."""

VERSION = "1.100"
# Individual face revisions change only when their designs do.
FAMILY_VERSIONS = {
    "Blood": VERSION,
    "Blood Mono": "1.000",
    "Blood Sans": VERSION,
    "Blood Serif": "1.000",
}
FAMILIES = tuple(FAMILY_VERSIONS)
STYLES = (
    ("Light", 300, False),
    ("LightItalic", 300, True),
    ("Regular", 400, False),
    ("Italic", 400, True),
    ("Medium", 500, False),
    ("MediumItalic", 500, True),
    ("Bold", 700, False),
    ("BoldItalic", 700, True),
)
