*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
Clicking a tag shows only sources with that tag
    [Tags]  story97
    Add tagged source fixtures
    Go To  ${HOME_URL}
    Click  .tag:text-is("robotics") >> nth=0
    Get Property  id=search-query  value  ==  tag:robotics
    Get Element Count  .tag.active  ==  2
    ${references}=  Get Text  .references
    Should Contain  ${references}  TagFilterAlpha
    Should Contain  ${references}  TagFilterBeta
    Should Not Contain  ${references}  TagFilterGamma

Clicking a tag keeps the current search
    [Tags]  story97
    Add tagged source fixtures
    Search Sources  TagFilter
    Click  .tag:text-is("machine learning") >> nth=0
    Get Property  id=search-query  value  ==  TagFilter tag:"machine learning"
    ${references}=  Get Text  .references
    Should Contain  ${references}  TagFilterAlpha
    Should Contain  ${references}  TagFilterGamma
    Should Not Contain  ${references}  TagFilterBeta

Clicking a filtered tag again removes the tag filter
    [Tags]  story97
    Add tagged source fixtures
    Search Sources  year:2051 tag:robotics
    Click  .tag.active:text-is("robotics")
    Get Property  id=search-query  value  ==  year:2051
    Get Element Count  .tag.active  ==  0

Tag filter can be typed together with a plain search
    [Tags]  story97
    Add tagged source fixtures
    Search Sources  TagJournalBeta tag:robotics
    ${references}=  Get Text  .references
    Should Contain  ${references}  TagFilterBeta
    Should Not Contain  ${references}  TagFilterAlpha
    Should Not Contain  ${references}  TagFilterGamma

Tag filter ignores case but needs the whole tag
    [Tags]  story97
    Add tagged source fixtures
    Search Sources  tag:ROBOTICS
    ${references}=  Get Text  .references
    Should Contain  ${references}  TagFilterAlpha
    Should Contain  ${references}  TagFilterBeta
    Search Sources  tag:robot
    Get Text  body  *=  No matching sources found.

A plain word also finds tags
    [Tags]  story97
    Add tagged source fixtures
    Search Sources  robotics
    ${references}=  Get Text  .references
    Should Contain  ${references}  TagFilterAlpha
    Should Contain  ${references}  TagFilterBeta
    Should Not Contain  ${references}  TagFilterGamma

Tag is suggested as a search field
    [Tags]  story97
    Go To  ${HOME_URL}
    Click  id=search-query
    Keyboard Input  type  ta
    Get Element States  id=search-field-tag  contains  visible

Typing tag: suggests the tags in use
    [Tags]  story97
    Add tagged source fixtures
    Go To  ${HOME_URL}
    Click  id=search-query
    Keyboard Input  type  tag:
    Get Element States  id=search-fields >> [data-tag="robotics"]  contains  visible
    Get Text  id=search-fields >> [data-tag="robotics"] >> .suggestion-count  ==  2
    Keyboard Input  type  mach
    Get Element States  id=search-fields >> [data-tag="robotics"]  contains  hidden
    Keyboard Key  press  ArrowDown
    Keyboard Key  press  Enter
    Get Property  id=search-query  value  ==  tag:"machine learning"
    Keyboard Key  press  Enter
    ${references}=  Get Text  .references
    Should Contain  ${references}  TagFilterAlpha
    Should Contain  ${references}  TagFilterGamma
    Should Not Contain  ${references}  TagFilterBeta

Tag with quotation marks is rejected
    [Tags]  story97
    Add Source  book  quoted2054
    ...  author=Tea TagQuote
    ...  title=TagFilterQuote
    ...  publisher=TagPressQuote
    ...  year=2054
    Try To Add Tag  quoted2054  say "hi"
    Get Text  .flashes  *=  Tag cannot contain quotation marks.
    Get Element Count  .tag  ==  0

*** Keywords ***
Add tagged source fixtures
    Add Source  book  tagalpha2051
    ...  author=Tilda TagNorth
    ...  title=TagFilterAlpha
    ...  publisher=TagPressAlpha
    ...  year=2051
    Add Tag  tagalpha2051  robotics
    Add Tag  tagalpha2051  machine learning

    Add Source  article  tagbeta2052
    ...  author=Tuomas TagSouth
    ...  title=TagFilterBeta
    ...  journal=TagJournalBeta
    ...  year=2052
    Add Tag  tagbeta2052  robotics

    Add Source  inproceedings  taggamma2053
    ...  author=Toni TagWest
    ...  title=TagFilterGamma
    ...  booktitle=TagMeetingGamma
    ...  year=2053
    Add Tag  taggamma2053  machine learning
