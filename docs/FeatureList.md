## Meta chart tool - Nov 1st
 - [ ] leader image and aspects usage
    - Leader image pull (automate from search)
 - [ ] API integration for both standings and leader/base usage using standings csv

## Deployment
[x] add additional hotkeys for deployment `Shift + 1 - 0`
[ ] select match row, and grab associated assets -> name, leader, base deployment using matches spreadsheet
[ ] custom rearrange assets
[ ] more compact design for deployment screen

## Deck List Importer/Image Generator - Nov 1st
- [x] grid consistent sizing
- [x] something wrong with sideboard generation
- [x] Option to hide leader and base
- [x] set ASCing order + card number ASC order of cards
- [ ] need new use case where we can add cards with out data, but add for draft list

## Draft table overlay -
- [ ] Shows player leader choices during drafting

## Configuration V2
TBD 

## Draft list
- [x] push selected card to list, using same search with hot key shortcut
- [x] drop down to push to staging and production
  - [x] toggle to stage to deployment, stage (default), stage+production
- [x] separate instances of presentation
  - [x] files for window instances with dimensions and background color?
  - [x] with deck name for window?
  - [x] Add deck name cell above list
- [x] persist draft lists, multiple lists (packs), and aggregate to master list
- [x] aspects/ additional data, card cost
- [x] Alternating colors for rows (styling)
- [x] Stacking multiple cards
- [x] melee gg/swudb export (but need to figure out leader/base)
- [x] checkout https://github.com/facit/decklister
- [x] auto-complete (not important)

### Visual image
- [x] sorting by card cost/aspect and their card count (and or visual representation of sorted cards)
- [x] information/text represtation for the casters (draft pool)
- [x] import cards from melee.gg/swu-db.com
- [x] sideboard functionality with toggle

## Websockets
- [x] remote push cards to production
    - separate laptop ok
    - manipulate existing images only
