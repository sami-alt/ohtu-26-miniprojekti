*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***

Add Tag button opens a form where a tag can be entered
    Add Untagged Source
    Click  button:has-text("Add Tag")
    Wait For Elements State  dialog[open]  visible
    Fill Text  dialog[open] input[name="tag"]  example-tag
    ${tag}=  Get Property  dialog[open] input[name="tag"]  value
    Should Be Equal  ${tag}  example-tag

Tag can be added through the dialog
    Add Untagged Source
    Click  button:has-text("Add Tag")
    Fill Text  dialog[open] input[name="tag"]  added-tag
    Click  dialog[open] button >> text=Add
    Wait For Elements State  .tag  visible
    ${tag}=  Get Text  .tag
    Should Be Equal  ${tag}  added-tag

Tag can be removed with its X button
    Add Untagged Source
    Click  button:has-text("Add Tag")
    # The apostrophe must not break the confirm dialog
    Fill Text  dialog[open] input[name="tag"]  O'Brien's notes
    Click  dialog[open] button >> text=Add
    Wait For Elements State  .tag  visible
    ${confirm}=  Promise To  Wait For Alert  action=accept
    ...  text=Are you sure you want to delete O'Brien's notes tag?
    Click  button[aria-label="Remove O'Brien's notes"]
    Wait For  ${confirm}
    Wait For Elements State  .tag  detached

Demo data comes with tags
    Go To  ${HOME_URL}/seed_demo
    Search Sources  tag:robotics
    Get Element Count  .tag.active  >  1

*** Keywords ***
Add Untagged Source
    Add Source  book  untagged2050
    ...  author=Una Tagless
    ...  title=Nothing Tagged Yet
    ...  publisher=Plain Press
    ...  year=2050
