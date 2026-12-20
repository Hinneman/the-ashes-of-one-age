# Character relationships

How the cast hangs together, drawn from the bible's §6 (Cast). The bible is the source; when a relationship changes there, change it here too.

- Thick arrows: family.
- Plain lines: love, friendship, teaching, command.
- Dotted lines: enmity and old wrongs.
- [N]: the novel's own invention.

Not placed yet, because the bible doesn't say: who gave Cyrus his ring, how Emily and Raúl are related, and who Fran and Nala are to Loraine.

```mermaid
flowchart LR

  subgraph Royal["The royal house"]
    Pikemead["Queen Pikemead"]
    Vorgoth["Vorgoth<br/>Guard of the North, Rimgard"]
    Gormander["Gormander<br/>King of Meldore"]
    Jezmina["Jezmina<br/>Queen of Orindell"]
  end
  Pikemead ==>|eldest son| Vorgoth
  Pikemead ==>|son| Gormander
  Pikemead ==>|youngest| Jezmina

  subgraph Hale["The Hales [N]"]
    Wenna["Wenna Hale [N]<br/>widow, Longkeep"]
    Ada["Ada Hale [N]<br/>the Flameborn"]
    Pip["Pip [N]<br/>died in the hungry years"]
  end
  Wenna ==>|mother of| Ada
  Wenna ==>|mother of| Pip
  Ada ==>|sister of| Pip

  subgraph Skree["The Skrees"]
    Athalan["Athalan Skree<br/>hunter, deserter"]
    Talion["Talion Skree ('munchkin')<br/>commander, later fell commander"]
  end
  Athalan ==>|older sister of| Talion

  subgraph Anders["The Anderses"]
    Oswald["Oswald Anders<br/>blacksmith"]
    Rochelle["Rochelle Anders"]
  end
  Oswald ==>|father of| Rochelle

  subgraph Hawthorn["The Hawthorns"]
    Braelyn["Braelyn Hawthorn<br/>architect"]
    Cade["Cade Hawthorn<br/>carpenter"]
  end
  Braelyn ==>|favourite aunt of| Cade

  subgraph Reed["The Reeds"]
    Hannah["Hannah Reed"]
    Marianne["Marianne Reed"]
  end
  Hannah ==>|mother of| Marianne

  subgraph WalkerFam["Walker's family"]
    Walker["Walker<br/>foreman, patient A.052"]
    WalkerKin["wife and daughter [N]<br/>down in the well"]
  end
  Walker ==>|husband and father| WalkerKin

  subgraph Guard["The Elder Guard"]
    Arkwright["Captain Arkwright"]
    Tom["Tom Arrow [N]"]
    Handful["the handful in the vessels [N]<br/>dark, Ch. 29"]
  end
  Arkwright ---|"chose her, or let her go; knew her family [N]"| Ada
  Arkwright --- Tom
  Arkwright --- Handful
  Ada ---|comrades| Handful

  subgraph North["Rimgard's camp, Ch. 13 [N]"]
    Hesk["Colonel Hesk [N]"]
    Scouts["Brann, Ilse [N]<br/>scouts"]
    Corso["Corso [N]"]
  end
  Hesk ---|her colonel| Athalan
  Scouts ---|fellow scouts| Athalan
  Corso -.-|rival| Talion

  Balthazar["Balthazar<br/>alchemist"]
  Emily["Emily Fray<br/>farmer"]
  Valory["Valory<br/>balladeer"]
  Cyrus["Commander Cyrus"]
  Raul["Raúl"]
  Loraine["Loraine Crim<br/>researcher"]
  MeiYin["Mei-Yin Chen<br/>trader"]
  Ramone["Ramone Jones<br/>editor"]
  Crowley["Alden Crowley<br/>collector"]
  Helen["Helên"]
  Salim["Salim"]

  Jezmina ---|love| Emily
  Valory ---|"taught her the lyre; blood oath"| Jezmina
  Cyrus ---|led her caravan| Jezmina
  Emily ---|the kettle| Raul
  Balthazar ---|"friend; she lent him her glass [N]"| Loraine
  Balthazar ---|"made his vessel; the ring he never gave [N]"| Oswald
  Balthazar ---|"watched him at the well [N]"| Walker
  Balthazar ---|"brews her potions [N]"| Ada
  Cade ---|old friend| MeiYin
  Helen ---|"'Yours forever'"| Salim

  Oswald ---|surrogate father| Ada
  Emily ---|heart of the base| Ada
  Athalan ---|read the stitch-holes of her badge| Ada
  Ramone ---|wants her story written| Ada
  Crowley ---|seems to know what she is| Ada

  Athalan -.-|sworn to hunt| Vorgoth
  Vorgoth -.-|spiked his wine| Gormander
  Vorgoth -.-|struck her at the ball| Jezmina
  Ramone -.-|satirised| Gormander
  Rochelle -.-|"burned his forge; the Wailing Blade"| Oswald
  Cade -.-|"'borrowed' his chest"| Oswald
```
