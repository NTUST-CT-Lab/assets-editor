from typing import (Optional, Iterable, )

from PySide6.QtCore import (QObject, )
from PySide6.QtGui import (QPixmap, QIcon, )

from .settings import (load_localization, )
from .editor import *
from .editor.interface import *
from .editor.management import *

l10n = load_localization("assets")
_ = l10n.gettext

def setup_carousel_editor(
        resourceManager: ResourceManager,
        imagePickerTranslation: ImagePickerTranslation,
        parent: Optional[QObject] = None, /,
        labelText: Optional[str] = None,
        imageExtensions: Iterable[str] = [".png", ".jpg", ".jpeg", ".bmp", ".gif", ],
        windowIcon: Optional[QPixmap | QIcon] = None,
    ):
    return ArrayEditor(
        lambda idx: VStringMappingPreviewableEditor(
            {
                "title": StringEditor(parent, labelText=_("Title"), ),
                "description": StringEditor(parent, labelText=_("Description"), ),
                "image": ImagePicker(
                    resourceManager,
                    imageExtensions,
                    parent,
                    labelText=_("Image"),
                    windowIcon=windowIcon,
                    translation=imagePickerTranslation,
                ),
            },
            parent,
            labelText=_("Carousel") + f" {idx}",
            windowIcon=windowIcon,
        ),
        parent,
        labelText=labelText,
    )

def setup_editor(
        resourceManager: ResourceManager,
        imagePickerTranslation: ImagePickerTranslation,
        parent: Optional[QObject] = None, /,
        labelText: Optional[str] = None,
        imageExtensions: Iterable[str] = [".png", ".jpg", ".jpeg", ".bmp", ".gif", ],
        websitePrefix: Iterable[str] = ["https://", "http://", ],
        googleScholarPrefix: Iterable[str] = ["https://scholar.google.com/", ],
        absolutePathPrefix: Iterable[str] = ["/", ],
        windowIcon: Optional[QPixmap | QIcon] = None,
    ):
    # register built-in editors
    return TabStringMappingEditor(
        {
            "lab": VStringMappingEditor(
                {
                    "name": StringEditor(parent, labelText=_("Name"), ),
                    "name_mainlang": StringEditor(parent, labelText=_("Name (Main Language)"), ),
                    "name_sublang": StringEditor(parent, labelText=_("Name (Sub Language)"), ),
                    "description": StringEditor(parent, labelText=_("Description"), ),
                    "phone": StringEditor(parent, labelText=_("Phone"), ),
                    "email": StringEditor(parent, labelText=_("Email"), ),
                    "location": StringEditor(parent, labelText=_("Location"), ),
                    "access_time": StringEditor(parent, labelText=_("Access Time"), ),
                    "university": VStringMappingPreviewableEditor(
                        {
                            "name": StringEditor(parent, labelText=_("Name"), ),
                            "website": PrefixStringEditor(
                                websitePrefix,
                                parent,
                                labelText=_("Website"),
                            ),
                            "address": StringEditor(parent, labelText=_("Address"), ),
                            "phone": StringEditor(parent, labelText=_("Phone"), ),
                        },
                        parent,
                        labelText=_("University"),
                        windowIcon=windowIcon,
                    ),
                    "college": VStringMappingPreviewableEditor(
                        {
                            "name": StringEditor(parent, labelText=_("Name"), ),
                            "website": PrefixStringEditor(
                                websitePrefix,
                                parent,
                                labelText=_("Website"),
                            ),
                        },
                        parent,
                        labelText=_("College"),
                        windowIcon=windowIcon,
                    ),
                    "department": VStringMappingPreviewableEditor(
                        {
                            "name": StringEditor(parent, labelText=_("Name"), ),
                            "website": PrefixStringEditor(
                                websitePrefix,
                                parent,
                                labelText=_("Website"),
                            ),
                        },
                        parent,
                        labelText=_("Department"),
                        windowIcon=windowIcon,
                    ),
                    "college_department": StringEditor(parent, labelText=_("College & Department Name"), ),
                    "pi": VStringMappingPreviewableEditor(
                        {
                            "name": StringEditor(parent, labelText=_("PI Name"), ),
                            "description": StringEditor(parent, labelText=_("Description"), ),
                            "title": StringEditor(parent, labelText=_("PI Title"), ),
                            "name_title": StringEditor(parent, labelText=_("Name & Title"), ),
                            "company": StringEditor(parent, labelText=_("Company"), ),
                            "department": StringEditor(parent, labelText=_("Department"), ),
                            "company_department": StringEditor(parent, labelText=_("Company & Department Name"), ),
                            "team": StringEditor(parent, labelText=_("Team"), ),
                            "image": ImagePicker(
                                resourceManager,
                                imageExtensions,
                                parent,
                                labelText=_("Headshot"),
                                windowIcon=windowIcon,
                                translation=imagePickerTranslation,
                            ),
                            "phone": StringEditor(parent, labelText=_("Phone"), ),
                            "email": StringEditor(parent, labelText=_("Email"), ),
                            "location": StringEditor(parent, labelText=_("Location"), ),
                            "location_link": PrefixStringEditor(
                                websitePrefix,
                                parent,
                                labelText=_("Location Website"),
                            ),
                            "google_scholar": PrefixStringEditor(
                                googleScholarPrefix,
                                parent,
                                labelText=_("Google Scholar"),
                            ),
                        },
                        parent,
                        labelText=_("Principal Investigator"),
                        windowIcon=windowIcon,
                    ),
                    "members": PreviewableArrayEditor(
                        lambda idx: VStringMappingPreviewableEditor(
                            {
                                "name": StringEditor(parent, labelText=_("Member Name"), ),
                                "titles": ArrayEditor(
                                    lambda idx2: StringEditor(
                                        parent, labelText=_("Member Title") + f" {idx2}",
                                    ),
                                    parent,
                                    labelText=_("Titles"),
                                ),
                                "image": ImagePicker(
                                    resourceManager,
                                    imageExtensions,
                                    parent,
                                    labelText=_("Headshot"),
                                    windowIcon=windowIcon,
                                    translation=imagePickerTranslation,
                                ),
                                "email": StringEditor(parent, labelText=_("Email"), ),
                                "email_edu": StringEditor(parent, labelText=_("Email (School)"), ),
                                "research": StringEditor(parent, labelText=_("Research"), ),
                                "bio": StringEditor(parent, labelText=_("Bio"), ),
                            },
                            parent,
                            labelText=_("Member") + f" {idx}",
                            windowIcon=windowIcon,
                        ),
                        parent,
                        labelText=_("Members"),
                        windowIcon=windowIcon,
                    ),

                },
                parent,
                labelText=_("Lab Info"),
            ),
            "nav": ArrayEditor(
                lambda idx: VStringMappingPreviewableEditor(
                    {
                        "title": StringEditor(parent, labelText=_("Title"), ),
                        "link": PrefixStringEditor(
                            absolutePathPrefix,
                            parent,
                            labelText=_("Link"),
                        ),
                    },
                    parent,
                    labelText=_("Navigation Item") + f" {idx}",
                    windowIcon=windowIcon,
                ),
                parent,
                labelText=_("Navigation Menu"),
            ),
            "home": VStringMappingEditor(
                {
                    "hero": VStringMappingPreviewableEditor(
                        {
                            "carousel": setup_carousel_editor(
                                resourceManager,
                                imagePickerTranslation,
                                parent,
                                labelText=_("Carousel"),
                                imageExtensions=imageExtensions,
                                windowIcon=windowIcon,
                            ),
                        },
                        parent,
                        labelText=_("Hero Section"),
                        windowIcon=windowIcon,
                    ),
                    "introduction": VStringMappingPreviewableEditor(
                        {
                            "title": StringEditor(parent, labelText=_("Title"), ),
                            "content": StringEditor(parent, labelText=_("Content"), ),
                        },
                        parent,
                        labelText=_("Introduction Section"),
                        windowIcon=windowIcon,
                    ),
                    "research": VStringMappingPreviewableEditor(
                        {
                            "title": StringEditor(parent, labelText=_("Title"), ),
                            "list": ArrayEditor(
                                lambda idx: VStringMappingPreviewableEditor(
                                    {
                                        "icon": StringEditor(parent, labelText=_("Icon"), ),
                                        "icon_color": RGBAPicker(
                                            parent, labelText=_("Icon Color"),
                                            windowIcon=windowIcon,
                                        ),
                                        "title": StringEditor(parent, labelText=_("Title"), ),
                                        "description": StringEditor(parent, labelText=_("Description"), ),
                                        "tags": PreviewableArrayEditor(
                                            lambda idx2: StringEditor(
                                                parent,
                                                labelText=_("Tag") + f" {idx2}",
                                            ),
                                            parent,
                                            labelText=_("Tags"),
                                            windowIcon=windowIcon,
                                        ),
                                    },
                                    parent,
                                    labelText=_("Research Item") + f" {idx}",
                                    windowIcon=windowIcon,
                                ),
                                parent,
                                labelText=_("Research List"),
                            ),
                        },
                        parent,
                        labelText=_("Research Section"),
                        windowIcon=windowIcon,
                    ),
                    "activities": VStringMappingPreviewableEditor(
                        {
                            "title": StringEditor(parent, labelText=_("Title"), ),
                            "carousel": setup_carousel_editor(
                                resourceManager,
                                imagePickerTranslation,
                                parent,
                                labelText=_("Carousel"),
                                imageExtensions=imageExtensions,
                                windowIcon=windowIcon,
                            ),
                        },
                        parent,
                        labelText=_("Activity Section"),
                        windowIcon=windowIcon,
                    ),
                },
                parent,
                labelText=_("Home Page"),
            ),
            "equipment": VStringMappingEditor(
                {
                    "title": StringEditor(parent, labelText=_("Title"), ),
                    "slideshow": VStringMappingPreviewableEditor(
                        {
                            "title": StringEditor(parent, labelText=_("Title"), ),
                            "carousel": setup_carousel_editor(
                                resourceManager,
                                imagePickerTranslation,
                                parent,
                                labelText=_("Carousel"),
                                imageExtensions=imageExtensions,
                                windowIcon=windowIcon,
                            ),
                        },
                        parent,
                        labelText=_("Slideshow Section"),
                        windowIcon=windowIcon,
                    ),
                    "introduction": VStringMappingPreviewableEditor(
                        {
                            "title": StringEditor(parent, labelText=_("Title"), ),
                            "list": setup_carousel_editor(
                                resourceManager,
                                imagePickerTranslation,
                                parent,
                                labelText=_("Equipment List"),
                                imageExtensions=imageExtensions,
                                windowIcon=windowIcon,
                            ),
                        },
                        parent,
                        labelText=_("Introduction Section"),
                        windowIcon=windowIcon,
                    ),
                },
                parent,
                labelText=_("Equipment Page"),
            ),
            "pi": VStringMappingEditor(
                {
                    "bio": VStringMappingPreviewableEditor(
                        {
                            "title": StringEditor(parent, labelText=_("PI Title"), ),
                            "education": VStringMappingEditor(
                                {
                                    "title": StringEditor(parent, labelText=_("Education Title"), ),
                                    "list": ArrayEditor(
                                        lambda idx: VStringMappingPreviewableEditor(
                                            {
                                                "degree": StringEditor(parent, labelText=_("Degree"), ),
                                                "field": StringEditor(parent, labelText=_("Field"), ),
                                                "university": StringEditor(parent, labelText=_("Institution"), ),
                                                "field_degree": StringEditor(parent, labelText=_("Field & Degree Name"), ),
                                            },
                                            parent,
                                            labelText=_("Education") + f" {idx}",
                                            windowIcon=windowIcon,
                                        ),
                                        parent,
                                        labelText=_("Education List"),
                                    ),
                                },
                                parent,
                                labelText=_("Education"),
                            ),
                            "work": VStringMappingEditor(
                                {
                                    "title": StringEditor(parent, labelText=_("Work Title"), ),
                                    "list": ArrayEditor(
                                        lambda idx: VStringMappingPreviewableEditor(
                                            {
                                                "company": StringEditor(parent, labelText=_("Company"), ),
                                                "department": StringEditor(parent, labelText=_("Department"), ),
                                                "position": StringEditor(parent, labelText=_("Position"), ),
                                                "duration": StringEditor(parent, labelText=_("Duration"), ),
                                            },
                                            parent,
                                            labelText=_("Work Experience") + f" {idx}",
                                            windowIcon=windowIcon,
                                        ),
                                        parent,
                                        labelText=_("Work Experience List"),
                                    ),
                                },
                                parent,
                                labelText=_("Work Experience"),
                            ),
                        },
                        parent,
                        labelText=_("Bio Section"),
                        windowIcon=windowIcon,
                    ),
                },
                parent,
                labelText=_("Principal Investigator"),
            ),
            "members": VStringMappingEditor(
                {
                    "title": StringEditor(parent, labelText=_("Title"), ),
                    "filter": VStringMappingPreviewableEditor(
                        {
                            "all": StringEditor(parent, labelText=_("All"), ),
                        },
                        parent,
                        labelText=_("Filter"),
                        windowIcon=windowIcon,
                    ),
                },
                parent,
                labelText=_("Members Page"),
            ),
            "publications": VStringMappingEditor(
                {
                    "title": StringEditor(parent, labelText=_("Title"), ),
                    "filter": VStringMappingPreviewableEditor(
                        {
                            "all": StringEditor(parent, labelText=_("All"), ),
                            "keyword": StringEditor(parent, labelText=_("Keyword"), ),
                            "placeholder": StringEditor(parent, labelText=_("Placeholder"), ),
                            "year": StringEditor(parent, labelText=_("Year"), ),
                            "tag": StringEditor(parent, labelText=_("Tag"), ),
                        },
                        parent,
                        labelText=_("Filter"),
                        windowIcon=windowIcon,
                    ),
                    "list": ArrayEditor(
                        lambda idx: VStringMappingPreviewableEditor(
                            {
                                "title": StringEditor(parent, labelText=_("Paper Title"), ),
                                "authors": ArrayEditor(
                                    lambda idx2: StringEditor(parent, labelText=_("Author") + f" {idx2}", ),
                                    parent,
                                    labelText=_("Authors"),
                                ),
                                "journal": StringEditor(parent, labelText=_("Journal"), ),
                                "month": IntegerEditor((1, 12), parent, labelText=_("Month"), ),
                                "year": IntegerEditor((0, 5000), parent, labelText=_("Year"), ),
                                "volume": StringEditor(parent, labelText=_("Volume"), ),
                                "pages": StringEditor(parent, labelText=_("Pages"), ),
                                "link": PrefixStringEditor(
                                    websitePrefix,
                                    parent,
                                    labelText=_("Paper Link"),
                                ),
                                "google_scholar": PrefixStringEditor(
                                    googleScholarPrefix,
                                    parent,
                                    labelText=_("Google Scholar"),
                                ),
                                "tags": ArrayEditor(
                                    lambda idx3: VStringMappingPreviewableEditor(
                                        {
                                            "name": StringEditor(parent, labelText=_("Name"), ),
                                            "color": RGBAPicker(
                                                parent, labelText=_("Color"),
                                                windowIcon=windowIcon,
                                            ),
                                        },
                                        parent,
                                        labelText=_("Tag") + f" {idx3}",
                                        windowIcon=windowIcon,
                                    ),
                                    parent,
                                    labelText=_("Tags"),
                                ),
                            },
                            parent,
                            labelText=_("Publication") + f" {idx}",
                            windowIcon=windowIcon,
                        ),
                        parent,
                        labelText=_("Publication List"),
                    ),
                },
                parent,
                labelText=_("Publications Page"),
            ),
            "footer": VStringMappingEditor(
                {
                    "contact": VStringMappingPreviewableEditor(
                        {
                            "title": StringEditor(parent, labelText=_("Title"), ),
                        },
                        parent,
                        labelText=_("Contact Info"),
                        windowIcon=windowIcon,
                    ),
                    "social": VStringMappingPreviewableEditor(
                        {
                            "title": StringEditor(parent, labelText=_("Title"), ),
                            "github": PrefixStringEditor(
                                websitePrefix,
                                parent,
                                labelText=_("GitHub"),
                            ),
                        },
                        parent,
                        labelText=_("Social Media"),
                        windowIcon=windowIcon,
                    ),
                    "links": VStringMappingPreviewableEditor(
                        {
                            "title": StringEditor(parent, labelText=_("Title"), ),
                            "links": ArrayEditor(
                                lambda idx: VStringMappingPreviewableEditor(
                                    {
                                        "name": StringEditor(parent, labelText=_("Name"), ),
                                        "url": PrefixStringEditor(
                                            websitePrefix,
                                            parent,
                                            labelText=_("URL"),
                                        ),
                                    },
                                    parent,
                                    labelText=_("Link") + f" {idx}",
                                    windowIcon=windowIcon,
                                ),
                                parent,
                                labelText=_("Links"),
                            ),
                        },
                        parent,
                        labelText=_("Useful Links"),
                        windowIcon=windowIcon,
                    ),
                },
                parent,
                labelText=_("Footer"),
            ),
            "copyright": StringEditor(parent, labelText=_("Copyright")),
            "title": VStringMappingEditor(
                {
                    "format": StringEditor(parent, labelText=_("Format"), ),
                    "subformat": StringEditor(parent, labelText=_("Subformat"), ),
                    "trimming": StringEditor(parent, labelText=_("Trimming"), ),
                },
                parent,
                labelText=_("Title Format"),
            ),
            "datetime": VStringMappingEditor(
                {
                    "default_timezone": IntegerEditor((-12 * 60, 14 * 60), parent, labelText=_("Default Timezone (minutes)"), ),
                    "parser": VStringMappingPreviewableEditor(
                        {
                            "year": StringEditor(parent, labelText=_("Year"), ),
                            "month": StringEditor(parent, labelText=_("Month"), ),
                            "day": StringEditor(parent, labelText=_("Day"), ),
                            "hour": StringEditor(parent, labelText=_("Hour"), ),
                            "minute": StringEditor(parent, labelText=_("Minute"), ),
                            "second": StringEditor(parent, labelText=_("Second"), ),
                            "timezone": StringEditor(parent, labelText=_("Timezone"), ),
                        },
                        parent,
                        labelText=_("Datetime Parser"),
                        windowIcon=windowIcon,
                    ),
                    "format": VStringMappingPreviewableEditor(
                        {
                            "year": StringEditor(parent, labelText=_("Year"), ),
                            "month": StringEditor(parent, labelText=_("Month"), ),
                            "day": StringEditor(parent, labelText=_("Day"), ),
                            "hour": StringEditor(parent, labelText=_("Hour"), ),
                            "minute": StringEditor(parent, labelText=_("Minute"), ),
                            "second": StringEditor(parent, labelText=_("Second"), ),
                            "microsecond": StringEditor(parent, labelText=_("Microsecond"), ),
                            "year_month": StringEditor(parent, labelText=_("Year & Month"), ),
                            "month_day": StringEditor(parent, labelText=_("Month & Day"), ),
                            "year_month_day": StringEditor(parent, labelText=_("Year, Month & Day"), ),
                        },
                        parent,
                        labelText=_("Datetime Formatter"),
                        windowIcon=windowIcon,
                    )
                },
                parent,
                labelText=_("Datetime Settings"),
            ),
        },
        parent,
        labelText=labelText,
    )
