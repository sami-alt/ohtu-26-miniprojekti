*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
Source filtering controls are available on the home page
    [Tags]  story17
    Go To  ${HOME_URL}
    ${field_states}=  Get Element States  select[name="field"]
    Should Contain  ${field_states}  visible
    ${value_states}=  Get Element States  input[name="value"]
    Should Contain  ${value_states}  visible
    Get Text  body  *=  Clear filters
    FOR  ${field}  IN  author  title  publisher  year  journal  volume  number  pages  booktitle  type
        Get Element Count  select[name="field"] >> option[value="${field}"]  ==  1
    END

Sources can be filtered by author
    [Tags]  story17
    Add filtering source fixtures
    Go To  ${HOME_URL}
    Select Options By  select[name="field"]  value  author
    Fill Text  input[name="value"]  Mira AuthorNorth
    Click  text=Search
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by title
    [Tags]  story17
    Add filtering source fixtures
    Go To  ${HOME_URL}
    Select Options By  select[name="field"]  value  title
    Fill Text  input[name="value"]  FilterBookAlpha
    Click  text=Search
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by year
    [Tags]  story17
    Add filtering source fixtures
    Go To  ${HOME_URL}
    Select Options By  select[name="field"]  value  year
    Fill Text  input[name="value"]  2032
    Click  text=Search
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by article volume
    [Tags]  story17
    Add filtering source fixtures
    Go To  ${HOME_URL}
    Select Options By  select[name="field"]  value  volume
    Fill Text  input[name="value"]  FilterVolumeBeta42
    Click  text=Search
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by article number
    [Tags]  story17
    Add filtering source fixtures
    Go To  ${HOME_URL}
    Select Options By  select[name="field"]  value  number
    Fill Text  input[name="value"]  FilterIssueBeta7
    Click  text=Search
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by pages
    [Tags]  story17
    Add filtering source fixtures
    Go To  ${HOME_URL}
    Select Options By  select[name="field"]  value  pages
    Fill Text  input[name="value"]  FilterArticlePages101-109
    Click  text=Search
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by book publisher
    [Tags]  story17
    Add filtering source fixtures
    Go To  ${HOME_URL}
    Select Options By  select[name="field"]  value  publisher
    Fill Text  input[name="value"]  FilterPressAlpha
    Click  text=Search
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by journal
    [Tags]  story17
    Add filtering source fixtures
    Go To  ${HOME_URL}
    Select Options By  select[name="field"]  value  journal
    Fill Text  input[name="value"]  FilterJournalBeta
    Click  text=Search
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterPaperGamma

Sources can be filtered by conference booktitle
    [Tags]  story17
    Add filtering source fixtures
    Go To  ${HOME_URL}
    Select Options By  select[name="field"]  value  booktitle
    Fill Text  input[name="value"]  FilterMeetingGamma
    Click  text=Search
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterPaperGamma
    Should Not Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterArticleBeta

Sources can be filtered by source type
    [Tags]  story17
    Add filtering source fixtures
    Go To  ${HOME_URL}
    Select Options By  select[name="field"]  value  type
    Fill Text  input[name="value"]  book
    Click  text=Search
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterBookAlpha
    Should Not Contain  ${references}  FilterArticleBeta
    Should Not Contain  ${references}  FilterPaperGamma

Multiple filters show only sources matching every condition
    [Tags]  story17
    Add combined filter fixtures
    Go To  ${HOME_URL}
    Select Options By  select[name="field"] >> nth=0  value  author
    Fill Text  input[name="value"] >> nth=0  FilterSharedAuthor
    Click  text=Add filter
    Select Options By  select[name="field"] >> nth=1  value  year
    Fill Text  input[name="value"] >> nth=1  2041
    Click  text=Search
    ${references}=  Get Text  .references
    Should Contain  ${references}  FilterAndMatch
    Should Not Contain  ${references}  FilterAndWrongYear
    Should Not Contain  ${references}  FilterAndWrongAuthor

Clear filters restores the complete source listing
    [Tags]  story17
    Add filtering source fixtures
    Go To  ${HOME_URL}
    Select Options By  select[name="field"]  value  author
    Fill Text  input[name="value"]  Mira AuthorNorth
    Click  text=Search
    ${filtered_references}=  Get Text  .references
    Should Contain  ${filtered_references}  FilterBookAlpha
    Should Not Contain  ${filtered_references}  FilterArticleBeta
    Click  text=Clear filters
    ${all_references}=  Get Text  .references
    Should Contain  ${all_references}  FilterBookAlpha
    Should Contain  ${all_references}  FilterArticleBeta
    Should Contain  ${all_references}  FilterPaperGamma

An empty result shows a no matching sources message
    [Tags]  story17
    Add filtering source fixtures
    Go To  ${HOME_URL}
    Select Options By  select[name="field"]  value  author
    Fill Text  input[name="value"]  NoMatchingAuthor2044
    Click  text=Search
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
