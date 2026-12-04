@FR-6.6
Feature: Bear Trap icon
  While the Bear Trap event runs, an icon with a white bear face in the lower right corner of the
  world map and of the city shows the minutes left of the event. The reference screenshots in
  "ref/pb-hunt/beartrap/" were taken on the device during the event (SPEC.md §9.7).

  @AT-6.4
  Scenario Outline: The detection reports the Bear Trap icon with its minutes left
    When the detection runs on the reference screenshot "<screenshot>"
    Then the exit code is 0
    And the Bear Trap reads <bear trap>

    Examples:
      | screenshot                                 | bear trap    |
      | pb-hunt/beartrap/ref-btrap-icon-world.png  | 25 min left  |
      | pb-hunt/beartrap/ref-btrap-icon-city.png   | 24 min left  |
      | pb-hunt/beartrap/ref-btrap-world-23min.png | 23 min left  |
      | pb-hunt/beartrap/ref-btrap-world-22min.png | 22 min left  |
      | pb-hunt/beartrap/ref-btrap-world-21min.png | 21 min left  |
      | pb-hunt/beartrap/ref-btrap-world-20min.png | 20 min left  |
      | pb-hunt/beartrap/ref-btrap-world-popup.png | none         |
      | pb-hunt/pbh-search-icon.png                | none         |
      | pb-hunt/pbh-search-level-8.png             | none         |
      | flame-and-fangs-announced.png              | none         |
      | intel-x.png                                | none         |
