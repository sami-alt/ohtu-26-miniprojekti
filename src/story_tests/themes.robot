*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser

*** Test Cases ***
Day is the default in a fresh browser context
    New Context
    New Page  ${HOME_URL}
    Theme Should Be  light  Day
    Close Context

Day applies immediately and survives reload and navigation
    Theme Changes And Persists  dark  light  Day

Night applies immediately and survives reload and navigation
    Theme Changes And Persists  light  dark  Night

Plum applies immediately and survives reload and navigation
    Theme Changes And Persists  light  plum  Plum

Forest applies immediately and survives reload and navigation
    Theme Changes And Persists  light  forest  Forest

*** Keywords ***
Theme Changes And Persists
    [Arguments]  ${starting_theme}  ${theme}  ${label}
    Go To  ${HOME_URL}
    Select Options By  select#theme-select  value  ${starting_theme}
    Get Attribute  html  data-theme  ==  ${starting_theme}
    ${before}=  Get Style  body  background-color
    ${document_start}=  Evaluate JavaScript  ${None}  () => performance.timeOrigin

    Select Options By  select#theme-select  label  ${label}
    Theme Should Be  ${theme}  ${label}
    ${background}=  Get Style  body  background-color
    Should Not Be Equal  ${background}  ${before}
    ${after_change}=  Evaluate JavaScript  ${None}  () => performance.timeOrigin
    Should Be Equal  ${after_change}  ${document_start}  Changing the theme should not reload the page.

    Reload
    Theme Should Be  ${theme}  ${label}
    Get Style  body  background-color  ==  ${background}

    Click  role=link[name="Add source"]
    Get Url  ==  ${HOME_URL}/new_source
    Theme Should Be  ${theme}  ${label}
    Get Style  body  background-color  ==  ${background}

Theme Should Be
    [Arguments]  ${theme}  ${label}
    Get Attribute  html  data-theme  ==  ${theme}
    Get Selected Options  select#theme-select  value  ==  ${theme}
    Get Selected Options  select#theme-select  label  ==  ${label}
