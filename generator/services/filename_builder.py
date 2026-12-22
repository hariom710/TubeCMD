"""
Builds yt-dlp output templates (-o) from filename settings.

Templates are composed exclusively of allow-listed fields and safe literals.
"""
from .. import constants


def build_template(download_type, scope, template, custom_template,
                   playlist_folder, playlist_number, playlist_include_id,
                   container, has_multiple_sections=False):
    """Return the full yt-dlp -o template string."""
    base = constants.FILENAME_TEMPLATES.get(template, "%(title)s.%(ext)s")
    if template == "custom" and custom_template:
        base = custom_template

    # Ensure an extension placeholder exists.
    if "%(ext)s" not in base:
        base = base.rstrip() + ".%(ext)s"

    prefix = ""
    body = base
    if scope == constants.SCOPE_PLAYLIST:
        if playlist_folder:
            prefix = "%(playlist_title)s/"
        # Avoid doubling the index when the template already numbers items.
        if playlist_number and "%(playlist_index)" not in body:
            body = "%(playlist_index)03d - " + body
        if playlist_include_id:
            body = body.replace(".%(ext)s", " [%(id)s].%(ext)s")
    else:
        if playlist_include_id:
            body = body.replace(".%(ext)s", " [%(id)s].%(ext)s")

    if has_multiple_sections and "%(section_number)" not in body and "%(section_start)" not in body:
        body = body.replace(".%(ext)s", " - %(section_number)03d (%(section_start)s-%(section_end)s).%(ext)s")

    return prefix + body
