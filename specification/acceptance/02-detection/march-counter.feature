@FR-2.7
Feature: March queue counter
  "Marching N/M" top left on the world map tells how many march queues are busy. The panel
  stands at different heights; a popup over it makes the counter unreadable.

  @AT-2.7
  Scenario Outline: The march counter of a reference world map
    When the detection runs on the reference screenshot "<screenshot>"
    Then the march counter reads <counter>

    Examples:
      | screenshot                              | counter    |
      | hunt-2-world-queues-busy.png            | 6/6        |
      | hunt-2-world-no-popup.png               | 5/6        |
      | world-target-vanished.png               | 3/6        |
      | hunt-2-world-attack.png                 | 1/6        |
      | boss-2-world-no-popup.png               | unreadable |
      | pb-hunt/pbh-search-icon.png             | 1/6        |
      | pb-hunt/pbh-hunting-rally-message.png   | 2/6        |
      | pb-hunt/pbh-hunting-three-of-six.png    | 3/6        |
      | pb-hunt/pbh-hunting-five-of-six.png     | 5/6        |
      | pb-hunt/pbh-search-level-8.png          | 1/6        |
      | pb-hunt/pbh-search-rally-dialog.png     | unreadable |
