*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***

Add Tag button opens a form where a tag can be entered
    Go To  ${HOME_URL}/seed_demo
    Click  button:has-text("Add Tag") >> nth=0
    Wait For Elements State  dialog[open]  visible
    Fill Text  dialog[open] input[name="tag"]  example-tag
    ${tag}=  Get Property  dialog[open] input[name="tag"]  value
    Should Be Equal  ${tag}  example-tag
    
Tag can be added through the dialog
    Go To  ${HOME_URL}/seed_demo
    Click  button:has-text("Add Tag") >> nth=0
    Fill Text  dialog[open] input[name="tag"]  added-tag
    Click  dialog[open] button >> text=Add
    Wait For Elements State  .tag  visible
    ${tag}=  Get Text  .tag
    Should Be Equal  ${tag}  added-tag

Tag can be removed with its X button
    Go To  ${HOME_URL}/seed_demo
    Click  button:has-text("Add Tag") >> nth=0
    Fill Text  dialog[open] input[name="tag"]  removable-tag
    Click  dialog[open] button >> text=Add
    Wait For Elements State  .tag  visible
    Handle Future Dialogs  action=accept
    Click  button[aria-label="Remove removable-tag"]
    Wait For Elements State  .tag  detached
