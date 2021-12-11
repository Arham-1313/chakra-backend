# Utils
- WriteFile
- ParseXML (XML_to_JSON)
- ParseJSON (JSON to XML)

# Views
- getJSON for a page
- saveDraft
- Publish
- preview draft
- delete page
- Image upload
- Edit Menu / Footer options

# Models

- Page:
    - path, url (not if generated from path)
    - short_url
    - permission (reverse relation)

- Edit log
    - Time
    - Action (Published / Editted by)
    - Page
    - User