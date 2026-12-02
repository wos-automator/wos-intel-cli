@FR-6.2
Feature: Polar Terror screens
  The Polar Terror hunt runs on the world map, its search panel, the popup of a found beast, the
  "Hold a rally" dialog and the squad screen of the rally. The reference screenshots in
  "ref/pb-hunt/" were taken on the device (SPEC.md §9.1).

  @AT-6.1
  Scenario Outline: A Polar Terror screenshot is classified as the screen it shows
    When the detection runs on the reference screenshot "<screenshot>"
    Then the exit code is 0
    And the screen state is "<state>"

    Examples:
      | screenshot                                | state        |
      | pb-hunt/pbh-search-icon.png               | WORLD        |
      | pb-hunt/pbh-hunting-rally-message.png     | WORLD        |
      | pb-hunt/pbh-stamina-red-back.png          | WORLD        |
      | pb-hunt/pbh-search-select-polarterror.png | SEARCH       |
      | pb-hunt/pbh-search-level-8.png            | SEARCH       |
      | pb-hunt/pbh-search-rally-dialog.png       | RALLY_TARGET |
      | pb-hunt/pbh-stamina-red-rally.png         | RALLY_TARGET |
      | pb-hunt/pbh-search-rally-time.png         | RALLY_TIME   |
      | pb-hunt/pbh-search-rally-squad.png        | RALLY_SQUAD  |
      | pb-hunt/pbh-search-rally-squad-none.png   | RALLY_SQUAD  |
      | pb-hunt/pbh-search-rally-squad-one.png    | RALLY_SQUAD  |
      | pb-hunt/pbh-stamina-red-deploy.png        | RALLY_SQUAD  |
      | pb-hunt/pbh-stamina-dialog.png            | UNKNOWN      |

  @AT-6.2
  Scenario Outline: The search panel tells whether the level is at its highest value
    When the detection runs on the reference screenshot "<screenshot>"
    Then the search level is <level>

    Examples:
      | screenshot                                | level              |
      | pb-hunt/pbh-search-select-polarterror.png | below its maximum  |
      | pb-hunt/pbh-search-level-8.png            | at its maximum     |
      | pb-hunt/pbh-search-rally-dialog.png       | at its maximum     |

  @AT-6.3
  Scenario Outline: The rally squad shows the troop toggle, the troops and the stamina cost
    When the detection runs on the reference screenshot "<screenshot>"
    Then the troop toggle reads "<toggle>"
    And the troops read <troops>
    And the deploy cost is <cost>

    Examples:
      | screenshot                              | toggle       | troops | cost  |
      | pb-hunt/pbh-search-rally-squad.png      | Withdraw All | 172470 | white |
      | pb-hunt/pbh-search-rally-squad-none.png | Quick Select | 0      | white |
      | pb-hunt/pbh-search-rally-squad-one.png  | Withdraw All | 1      | white |
      | pb-hunt/pbh-stamina-red-deploy.png      | Withdraw All | 172470 | red   |
      | pb-hunt/pbh-stamina-restored.png        | Withdraw All | 172470 | white |
