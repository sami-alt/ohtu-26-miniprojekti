*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
Search field suggestions list every searchable field
    [Tags]  story17  story98
    Go To  ${HOME_URL}
    ${search_states}=  Get Element States  id=search-query
    Should Contain  ${search_states}  visible
    FOR  ${field}  IN  author  title  publisher  year  journal  volume  number  pages  booktitle  type
        Get Element Count  id=search-fields >> [role="option"][data-field="${field}"]  ==  1
    END

A plain word searches every field
    [Tags]  story98
    Add filtering source fixtures
    Search Sources  FilterJournalBeta
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterPaperGamma

Several plain words must all match
    [Tags]  story98
    Add filtering source fixtures
    Search Sources  Gamma 2033
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterPaperGamma
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterArticleBeta

A field suggestion can be chosen with the keyboard
    [Tags]  story98
    Add filtering source fixtures
    Go To  ${HOME_URL}
    Click  id=search-query
    Keyboard Input  type  ye
    Keyboard Key  press  ArrowDown
    Get Attribute  id=search-query  aria-activedescendant  ==  search-field-year
    Keyboard Key  press  Enter
    Get Property  id=search-query  value  ==  year:
    Get Attribute  id=search-query  aria-expanded  ==  false
    Keyboard Input  type  2032
    Keyboard Key  press  Enter
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterPaperGamma

A field suggestion can be chosen with the mouse
    [Tags]  story98
    Go To  ${HOME_URL}
    Click  id=search-query
    Click  id=search-field-author
    Get Property  id=search-query  value  ==  author:
    Get Attribute  id=search-query  aria-expanded  ==  false

Escape closes the field suggestions
    [Tags]  story98
    Go To  ${HOME_URL}
    Click  id=search-query
    Get Attribute  id=search-query  aria-expanded  ==  true
    Keyboard Key  press  Escape
    Get Attribute  id=search-query  aria-expanded  ==  false
    ${list_states}=  Get Element States  id=search-fields
    Should Contain  ${list_states}  hidden

Ctrl+K jumps to the search field
    [Tags]  story98
    Go To  ${HOME_URL}
    Get Element States  id=search-help  contains  visible
    Click  .page-heading h2
    Get Element States  id=search-query  not contains  focused
    Keyboard Key  press  ControlOrMeta+k
    Get Element States  id=search-query  contains  focused

A search with no matches leaves the caret at the end of the query
    [Tags]  story98
    Add filtering source fixtures
    Search Sources  FilterBookAlphaX
    Get Text  body  *=  No matching sources found.
    Get Element States  id=search-query  contains  focused
    Get Attribute  id=search-query  aria-expanded  ==  false
    Keyboard Key  press  Backspace
    Keyboard Key  press  Enter
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterArticleBeta
    Get Element States  id=search-query  not contains  focused

Sources can be filtered by author
    [Tags]  story17
    Add filtering source fixtures
    Search Sources By  author  Mira AuthorNorth
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by title
    [Tags]  story17
    Add filtering source fixtures
    Search Sources By  title  FilterBookAlpha
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by year
    [Tags]  story17
    Add filtering source fixtures
    Search Sources By  year  2032
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by article volume
    [Tags]  story17
    Add filtering source fixtures
    Search Sources By  volume  FilterVolumeBeta42
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by article number
    [Tags]  story17
    Add filtering source fixtures
    Search Sources By  number  FilterIssueBeta7
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by pages
    [Tags]  story17
    Add filtering source fixtures
    Search Sources By  pages  FilterArticlePages101-109
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by book publisher
    [Tags]  story17
    Add filtering source fixtures
    Search Sources By  publisher  FilterPressAlpha
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by journal
    [Tags]  story17
    Add filtering source fixtures
    Search Sources By  journal  FilterJournalBeta
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by conference booktitle
    [Tags]  story17
    Add filtering source fixtures
    Search Sources By  booktitle  FilterMeetingGamma
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterPaperGamma
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterArticleBeta

Sources can be filtered by source type
    [Tags]  story17
    Add filtering source fixtures
    Search Sources By  type  book
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterPaperGamma

Multiple filters show only sources matching every condition
    [Tags]  story17
    Add combined filter fixtures
    Search Sources  author:FilterSharedAuthor year:2041
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterAndMatch
    Should Not Contain  ${references}  FilterAndWrongYear
    Should Not Contain  ${references}  FilterAndWrongAuthor

Clear search restores the complete source listing
    [Tags]  story17
    Add filtering source fixtures
    Search Sources By  author  Mira AuthorNorth
    ${filtered_references}=  Get Text  .references
    Should Contain  ${filtered_references}  FilterBookAlpha
    Should Not Contain  ${filtered_references}  FilterArticleBeta
    Click  text=Clear search
    ${all_references}=  Get Text  .references
    Should Contain  ${all_references}  FilterBookAlpha
    Should Contain  ${all_references}  FilterArticleBeta
    Should Contain  ${all_references}  FilterPaperGamma

An empty result shows a no matching sources message
    [Tags]  story17
    Add filtering source fixtures
    Search Sources By  author  NoMatchingAuthor2044
    Get Text  body  *=  No matching sources found.

*** Keywords ***
Add filtering source fixtures
    Add Source  book  north2031
    ...  author=Mira AuthorNorth
    ...  title=FilterBookAlpha
    ...  publisher=FilterPressAlpha
    ...  year=2031

    Add Source  article  south2032
    ...  author=Niko AuthorSouth
    ...  title=FilterArticleBeta
    ...  journal=FilterJournalBeta
    ...  year=2032
    ...  volume=FilterVolumeBeta42
    ...  number=FilterIssueBeta7
    ...  pages=FilterArticlePages101-109

    Add Source  inproceedings  west2033
    ...  author=Oona AuthorWest
    ...  title=FilterPaperGamma
    ...  booktitle=FilterMeetingGamma
    ...  year=2033

Add combined filter fixtures
    Add Source  book  match2041
    ...  author=FilterSharedAuthor
    ...  title=FilterAndMatch
    ...  publisher=FilterAndPublisher
    ...  year=2041

    Add Source  article  wrongyear2042
    ...  author=FilterSharedAuthor
    ...  title=FilterAndWrongYear
    ...  journal=FilterAndJournal
    ...  year=2042

    Add Source  inproceedings  wrongauthor2041
    ...  author=FilterOtherAuthor
    ...  title=FilterAndWrongAuthor
    ...  booktitle=FilterAndConference
    ...  year=2041
