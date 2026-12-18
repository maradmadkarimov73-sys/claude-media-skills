> Read when: writing a search query or a filename — UCS CatIDs, the naming convention, and the words (synonyms, onomatopoeia, materials, actions, perspective) that make searches hit.

# Search vocabulary

## UCS in one paragraph

The Universal Category System (universalcategorysystem.com, free, v8.2.1) is the
sound-effects industry's shared category list: 82 categories, ~750 subcategories,
each with a **CatID** (e.g. `DOORWood`). Soundly, BaseHead, Soundminer, Pro Sound
Effects, BOOM, Sonniss and most pro libraries name and tag files with it, so a CatID
is the most precise search term there is. On free sites (Freesound, Pixabay) use the
CatID's *words* (`door wood`), not the code.

**There is no IMPACT or TRANSITION category.** Impacts are filed by material
(`METLImpt`, `WOODImpt`, `GLASImpt`…), by fight (`FGHTImpt`, `FGHTBf` = bodyfall), or
as designed (`DSGNImpt`, `DSGNBoom`). Transitions are `WHSH`/`SWSH`/`DSGNWhsh`.

## Role → CatIDs to try first

| Role | CatIDs |
|---|---|
| impact | `DSGNImpt` (stylised big hit) · `DSGNBoom` (sub hit, trailer low end) · `<MAT>Impt` (real) · `FGHTImpt` · `TOONImpt` |
| whoosh | `WHSH` (large object) · `SWSH` (small/fast: arm, sword) · `DSGNWhsh` (stylised) · `TOONSwsh` · `FIREWhsh` |
| riser | `DSGNRise` · `DSGNSynth` · `DSGNTonl` |
| stinger | `DSGNStngr` · `MUSCStngr` · `DSGNBram` (horn-like braam) |
| ui | `UIClick` (press) · `UIMvmt` (slide, swipe, open/close, appear) · `UIAlert` (notification) · `UIBeep` · `UIData` (scan, text-on) · `UIGlitch` · `MECHClik`/`MECHSwtch` (physical) |
| foley | `FOLYClth`/`CLOTHMvmt` · `FEETHmn` · `FOLYHand` · `FOLYProp` · `PAPRHndl` · `OBJ*` (bag, keys, coin, zipper) |
| ambience | `AMBRoom` (room tone) · `AMBUrbn` · `AMBForst` · `AMBOffc` · `AMBHome` · `AMBTraf` · `AMBSci` · `AMBFant` · `WIND` · `RAIN` |
| design | `DSGNDron` · `DSGNErie` · `DSGNMorph` · `DSGNGran` · `MAGShim` · `MAGSpel` · `SCIEnrg` · `ELECZap` |
| cartoon | `TOONBoing` · `TOONPop` · `TOONSqk` · `TOONStrch` · `TOONTwang` · `TOONZip` · `TOONSplt` |
| text on screen | `UIData` (typewriter-like data) · `COMType` (typewriter) · `CMPTKey` (keyboard) · `MAGShim` (sparkle reveal) |
| mechanism | `MECHLtch` · `MECHLock` · `MECHClik` · `MECHRtch` · `MECHSwtch` · `MECHLvr` · `METLHndl` · `PLASHndl` |
| gun handling | `GUNMech` (actions) · `GUNHndl` · `BLLTShel` (casings) · words: rack, charge, mag insert, mag drop, bolt, pump, cock |
| industrial | `MACHInd` · `MACHMech` · `MECHGear` · `MECHHydr` · `MOTRElec` · `TOOLPneu` · `AIRHiss` · `ELECBuzz` · `AMBInd` |
| tools | `TOOLHand` · `TOOLPowr` · `TOOLPneu` · `MECHRtch` · `METLFric` · `WOODFric` |
| wind | `WIND` · `WINDGust` · `WINDInt` (from inside) · `WINDTonl` (whistle/howl) · `WINDVege` (foliage) · `WINDTurb` |
| desktop / input | `UIClick` · `CMPTKey` · `CMPTMisc` (mouse) · `UIMvmt` (drag, window) · `MECHClik` |
| logo / reveal | `DSGNStngr` · `DSGNImpt` + `DSGNRise` · `MUSCChim`/`MUSCBell` |

## All CatIDs (UCS v8.2.1, ARCHIVED omitted)

CatID = category prefix + subcategory. `Misc` = everything else in that category.
`Tonl` = tonal/resonant ring · `Fric` = friction/scrape · `Hndl` = handling · `Mvmt` = movement · `Crsh` = crush/crash · `Brk` = break.

```
AIR: AIRBlow AIRBrst AIRHiss AIRMisc AIRSuck
AIRCRAFT: AERODoor AEROHeli AEROInt AEROJet AEROMech AEROMil AEROMisc AEROProp AERORadio AERORckt
ALARMS: ALRMBell ALRMBuzr ALRMClok ALRMElec ALRMMisc ALRMSirn
AMBIENCE: AMBAir AMBAlpn AMBAmus AMBBird AMBCele AMBCnst AMBDsrt AMBDsgn AMBEmrg AMBFant AMBFarm AMBForst AMBGras AMBHist AMBTech AMBHosp AMBInd AMBInsc AMBLake AMBMrkt AMBMisc AMBNaut AMBOffc AMBPark AMBPrisn AMBPrtst AMBPubl AMBRlgn AMBHome AMBRest AMBRoom AMBRurl AMBSchl AMBSci AMBSea AMBSprt AMBSubn AMBSwmp AMBTown AMBTraf AMBTran AMBTrop AMBTndra AMBUndr AMBUndwtr AMBUrbn AMBWar
ANIMALS: ANMLAmph ANMLAqua ANMLBat ANMLCat ANMLWcat ANMLDog ANMLWdog ANMLFarm ANMLHors ANMLInsc ANMLMisc ANMLPrim ANMLRept ANMLRdnt ANMLWild
BEEPS: BEEPAppl BEEP BEEPLofi BEEPMed BEEPTimer BEEPVeh
BELLS: BELLAnml BELLDoor BELLGong BELLHand BELLLrg BELLMisc
BIRDS: BIRDPrey BIRDCrow BIRDFowl BIRDMisc BIRDSea BIRDSong BIRDTrop BIRDWade
BOATS: BOATAir BOATWash BOATDoor BOATElec BOATFish BOATHorn BOATInt BOATMech BOATMil BOATMisc BOATMotr BOATRace BOATRow BOATSail BOATShip BOATStm BOATSub BOATUndwtr
BULLETS: BLLTBy BLLTImpt BLLTMisc BLLTRico BLLTShel
CARTOON: TOONAnml TOONBoing TOONClang TOONCreak TOONHorn TOONImpt TOONMach TOONMisc TOONMx TOONPluk TOONPop TOONShake TOONSplt TOONSqk TOONStrch TOONSwsh TOONTwang TOONVeh TOONVox TOONWarb TOONWhis TOONZip
CERAMICS: CERMBrk CERMCrsh CERMFric CERMHndl CERMImpt CERMMisc CERMMvmt CERMTonl
CHAINS: CHAINBrk CHAINHndl CHAINImpt CHAINMisc CHAINMvmt
CHEMICALS: CHEMAcid CHEMMisc CHEMReac
CLOCKS: CLOCKChim CLOCKMech CLOCKMisc CLOCKTick
CLOTH: CLOTHFlp CLOTHHndl CLOTHImpt CLOTHMisc CLOTHMvmt CLOTHRip
COMMUNICATIONS: COMAv COMCam COMCell COMMic COMMisc COMPhono COMRadio COMStatic COMTelm COMTelph COMTv COMTran COMType
COMPUTERS: CMPTDriv CMPTKey CMPTMisc
CREATURES: CREAAqua CREAAvian CREABeast CREABlob CREADino CREADrgn CREAElem CREAEthr CREAHmn CREAInsc CREAMisc CREAMnstr CREARept CREASmall CREASrce
CROWDS: CRWDAngr CRWDApls CRWDBatl CRWDCele CRWDCheer CRWDChld CRWDConv CRWDLaff CRWDLoop CRWDMisc CRWDPanic CRWDQuiet CRWDReac CRWDSing CRWDSprt CRWDWalla
DESIGNED: DSGNBass DSGNBoom DSGNBram DSGNDist DSGNDron DSGNErie DSGNEthr DSGNGran DSGNImpt DSGNMisc DSGNMorph DSGNRise DSGNRmbl DSGNRythm DSGNSrce DSGNStngr DSGNSynth DSGNTonl DSGNVocl DSGNWhsh
DESTRUCTION: DESTRClpse DESTRCrsh DESTRMisc
DIRT & SAND: DIRTCrsh DIRTDust DIRTHndl DIRTImpt DIRTMisc DIRTMvmt DIRTTonl
DOORS: DOORAntq DOORAppl DOORCab DOORComp DOORCreak DOORDungn DOORElec DOORGate DOORGlas DOORHdwr DOORTech DOORHydr DOORKnck DOORMetl DOORMisc DOORPlas DOORPrisn DOORRevl DOORSlid DOORSton DOORSwng DOORWood
DRAWERS: DRWRMetl DRWRMisc DRWRPlas DRWRWood
ELECTRICITY: ELECArc ELECBuzz ELECEmf ELECMisc ELECSprk ELECZap
EQUIPMENT: EQUIPBridle EQUIPTech EQUIPMisc EQUIPRec EQUIPSprt EQUIPTact
EXPLOSIONS: EXPLDsgn EXPLMisc EXPLReal
FARTS: FARTDsgn FARTMisc FARTReal
FIGHT: FGHTBf FGHTClth FGHTGrab FGHTImpt FGHTMisc
FIRE: FIREBurn FIREBrst FIRECrkl FIREGas FIREIgn FIREMisc FIRESizz FIRETrch FIRETurb FIREWhsh
FIREWORKS: FRWKComr FRWKMisc FRWKRec
FOLEY: FOLYClth FOLYFeet FOLYHand FOLYMisc FOLYProp
FOOD & DRINK: FOODCook FOODDrnk FOODEat FOODGware FOODIngr FOODKware FOODMisc FOODPour FOODTware
FOOTSTEPS: FEETAnml FEETCrea FEETHors FEETHmn FEETMisc
GAMES: GAMEArcd GAMEBoard GAMECas GAMEMisc GAMEVideo
GEOTHERMAL: GEOFuma GEOGeyser GEOLava GEOMisc GEOMudpot
GLASS: GLASBrk GLASCrsh GLASFric GLASHndl GLASImpt GLASMisc GLASMvmt GLASTonl
GORE: GOREBlood GOREBone GOREBurn GOREFlsh GOREMisc GOREOoze GORESrce GORESplt GORESqsh GOREStab
GUNS: GUNAntq GUNArtl GUNAuto GUNCano GUNHndl GUNTech GUNMech GUNMisc GUNPis GUNRif GUNShotg GUNSupr
HORNS: HORNAir HORNCele HORNMisc HORNTrad
HUMAN: HMNBlow HMNBrth HMNBurp HMNCough HMNHart HMNKiss HMNMisc HMNPee HMNSkin HMNSneez HMNSniff HMNSnor HMNSpit HMNVomit
ICE: ICEBrk ICECrsh ICEFric ICEHndl ICEImpt ICEMisc ICEMvmt ICETonl
LASERS: LASRBeam LASRGun LASRImpt LASRMisc
LEATHER: LETHRCreak LETHRHndl LETHRImpt LETHRMisc LETHRMvmt
LIQUID & MUD: LIQBubl LIQImpt LIQMisc LIQMvmt LIQSuct
MACHINES: MACHAmus MACHAntq MACHAppl MACHCnst MACHElev MACHEscl MACHFan MACHGrdn MACHGym MACHTech MACHHvac MACHInd MACHMech MACHMed MACHMisc MACHOffc MACHPump
MAGIC: MAGAngl MAGElem MAGEvil MAGMisc MAGPoof MAGShim MAGSpel
MECHANICAL: MECHClik MECHGear MECHHydr MECHLtch MECHLvr MECHLock MECHMisc MECHPuly MECHRtch MECHRelay MECHRolr MECHSwtch
METAL: METLBrk METLCrsh METLFric METLHndl METLImpt METLMisc METLMvmt METLTonl
MOTORS: MOTRAntq MOTRComb MOTRElec MOTRMisc MOTRSrvo MOTRTurb
MOVEMENT: MOVEActv MOVEAnml MOVECrea MOVECrwd MOVEHmn MOVEInsc MOVEMisc MOVEPres
MUSICAL: MUSCBell MUSCBrass MUSCChim MUSCChor MUSCExpr MUSCInst MUSCKeyd MUSCLoop MUSCMisc MUSCPerc MUSCTnprc MUSCPrfm MUSCPluck MUSCSmpl MUSCShake MUSCSong MUSCStngr MUSCStr MUSCSynth MUSCToy MUSCWind
NATURAL DISASTER: NATDAval NATDQuak NATDMisc NATDTorn NATDTsun NATDThyp NATDVolc
OBJECTS: OBJBag OBJBook OBJCoin OBJCont OBJFash OBJFurn OBJGrdn OBJGym OBJHsehld OBJJewl OBJKey OBJLug OBJMed OBJMisc OBJOffc OBJPack OBJTape OBJUmbr OBJWhled OBJWrite OBJZipr
PAPER: PAPRFltr PAPRFric PAPRHndl PAPRImpt PAPRMisc PAPRRip PAPRTonl
PLASTIC: PLASBrk PLASCrsh PLASFric PLASHndl PLASImpt PLASMisc PLASMvmt PLASTonl
RAIN: RAINClth RAINConc RAIN RAINGlas RAINInt RAINMetl RAINPlas RAINVege RAINWatr RAINWood
ROBOTS: ROBTMisc ROBTMvmt ROBTVox
ROCKS: ROCKBrk ROCKCrsh ROCKFric ROCKHndl ROCKImpt ROCKMisc ROCKMvmt ROCKTonl
ROPE: ROPECreak ROPEHndl ROPEImpt ROPEMisc ROPEMvmt
RUBBER: RUBRCrsh RUBRFric RUBRHndl RUBRImpt RUBRMisc RUBRMvmt RUBRTonl
SCIFI: SCIAlrm SCICmpt SCIDoor SCIEnrg SCIImpt SCIMach SCIMech SCIMisc SCIRetro SCIShip SCIVeh SCIWeap
SNOW: SNOWCrsh SNOWFric SNOWHndl SNOWImpt SNOWMisc SNOWMvmt
SPORTS: SPRTCourt SPRTField SPRTGym SPRTIndor SPRTMisc SPRTSkate SPRTTrck SPRTWatr SPRTWntr
SWOOSHES: SWSH WHSH
TOOLS: TOOLGrdn TOOLHand TOOLMisc TOOLPneu TOOLPowr
TOYS: TOYElec TOYMech TOYMisc
TRAINS: TRNBrake TRNClak TRNDoor TRNDiesl TRNElec TRNHspd TRNHorn TRNInt TRNMech TRNMisc TRNSteam TRNSbwy TRNTram
USER INTERFACE: UIAlert UIBeep UIClick UIData UIGlitch UIMisc UIMvmt
VEGETATION: VEGEGras VEGELeaf VEGEMisc VEGETree
VEHICLES: VEHAlrm VEHAntq VEHAtv VEHBike VEHBrake VEHBus VEHCar VEHCnst VEHDoor VEHElec VEHEmrg VEHFarm VEHFrght VEHBy VEHHorn VEHInt VEHJalop VEHMech VEHMil VEHMisc VEHMoto VEHRace VEHSirn VEHSkid VEHSusp VEHTire VEHTruck VEHUtil VEHWagn VEHWndw
VOICES: VOXAlien VOXBaby VOXCheer VOXChld VOXCry VOXEfrt VOXFem VOXFutz VOXHist VOXLaff VOXMale VOXMisc VOXReac VOXScrm VOXSing VOXWhsp
WATER: WATRBubl WATRDran WATRDrip WATRFizz WATRFlow WATRFoun WATRImpt WATRLap WATRMisc WATRMvmt WATRPlmb WATRPour WATRSplsh WATRSpray WATRStm WATRSurf WATRTurb WATRUndwtr WATRFall WATRWave
WEAPONS: WEAPArmr WEAPArro WEAPAxe WEAPBlnt WEAPBow WEAPKnif WEAPMisc WEAPPole WEAPSiege WEAPSwrd WEAPWhip
WEATHER: HAIL WTHR STORM THUN
WHISTLES: WHSTHmn WHSTMech WHSTMisc
WIND: WINDDsgn WIND WINDGust WINDInt WINDTonl WINDTurb WINDVege
WINDOWS: WNDWCover WNDWHdwr WNDWKnck WNDWMetl WNDWMisc WNDWPlas WNDWWood
WINGS: WINGBird WINGCrea WINGInsc WINGMisc
WOOD: WOODBrk WOODCrsh WOODFric WOODHndl WOODImpt WOODMisc WOODMvmt WOODTonl
```

## Filename convention (UCS)

```
CatID[-UserCategory]_FXName_CreatorID_SourceID[_UserData].wav
DOORWood_Heavy Oak Door Slam Close Up_SE_CueSheetC12.wav
WHSH-Fast_Air Pass By Short Bright_SE_Gen-ElevenSFX.wav
```

- `CatID`: exact case. Optional `-UserCategory` after a hyphen (`WHSH-Fast`).
- `FXName`: ≤ 25 characters ideally, Title Case, most important word first, spaces allowed.
- `CreatorID`: who made/recorded it (initials or studio).
- `SourceID`: library or project short name (`FS523456`, `GDC26`, `ProjX`).
- Separator is underscore only between fields; no underscores inside fields.

## Query grammar

`[object] [material] [action] [size/character] [perspective] [space]` → drop words until
results appear, add words until results are right. Order of importance: action ≈ object
> material > character > perspective.

### Actions (verbs libraries actually tag)

hit, impact, slam, smash, crash, break, shatter, crack, snap, pop, thud, thump, knock,
tap, click, clack, clatter, rattle, jingle, scrape, drag, slide, rub, squeak, creak,
groan, rip, tear, crumple, crinkle, rustle, flap, flutter, swish, whoosh, whip, swing,
pass-by, fly-by, drop, fall, bounce, roll, tumble, open, close, lock, latch, unzip,
pour, splash, drip, spray, fizz, sizzle, crackle, hiss, hum, buzz, whir, whine, beep,
ding, chime, ring, zap, charge, power-up, power-down, rise, sweep, swell, drone.

### Materials

metal (sheet, pipe, chain, tin can, steel plate) · wood (plank, branch, door, crate,
stick) · glass (bottle, window, wine glass) · plastic (bottle, case, tray) · ceramic
(plate, mug, tile) · paper/cardboard · cloth/fabric/leather · rubber · stone/rock/gravel
· dirt/sand/mud · water/liquid · ice/snow · flesh/body · electronic/synthetic.

### Character and size

small, light, tiny, delicate · medium · large, heavy, massive, huge · sharp, crisp,
bright, snappy, tight · soft, muffled, dull, damp, padded · deep, low, sub, boomy ·
high, thin, airy · metallic, tonal, resonant, ringing · gritty, dirty, crunchy,
distorted · clean, dry · wet, reverberant · fast, quick, short · slow, long, sustained
· cartoon, comedic · cinematic, trailer, epic · retro, 8-bit, chiptune, lo-fi · organic
vs synthetic · subtle.

### Perspective and space

close-up, close, CU, near · medium, MS · distant, far, BG (background) · interior/INT,
exterior/EXT · pass-by, approach, away, fly-by, Doppler · POV, onboard · dry, room,
hall, cave, tunnel, underwater, outdoor, slapback · mono, stereo, binaural, M/S, ambisonic.

### Onomatopoeia (useful on free sites, where uploaders type what they hear)

bang, boom, kaboom, crash, clang, clank, clink, ding, dong, bong, thud, thump, whomp,
wham, smack, slap, thwack, crunch, splat, splash, plop, blip, bloop, boop, beep, bleep,
ping, pew, zap, zing, zip, swoosh, swish, whoosh, woosh, fwoosh, vroom, whirr, buzz,
hiss, fizz, pop, poof, boing, sproing, twang, squeak, creak, tick, tock, click, clack.

### Synonym swaps when a search is dry

| Word | Also try |
|---|---|
| whoosh | swish, swoosh, woosh, pass-by, fly-by, swipe, air, wind gust short, transition |
| impact | hit, thud, slam, punch, boom, smash, collision, drop |
| riser | rise, build, swell, uplifter, tension, sweep up, reverse cymbal, crescendo |
| stinger | sting, hit, accent, braam, shock, stab |
| UI click | button, tap, tick, select, toggle, interface, menu |
| notification | alert, chime, ding, ping, message, pop-up |
| ambience | atmosphere, atmos, bg, background, room tone, environment, soundscape, bed |
| glitch | digital error, data, stutter, malfunction, bitcrush, static |
| sparkle | shimmer, twinkle, magic, glitter, chime, fairy dust |
| footsteps | steps, walk, run, feet, shoe, boots, heels, sneakers + surface |
| bodyfall | body drop, fall, thud body |
| crowd | walla, murmur, people, chatter, audience |

### Trailer and design jargon

braam, boom, hit, sub drop, downer, riser, uplifter, reverse, suck-back, whoosh-in,
stinger, swell, drone, pulse, ticker, tension bed, sound logo, ident, sweetener, LFE.

## Negative terms (put in `cue.query.avoid`)

`music`, `loop` (for one-shots), `voice`, `vocal` (unless wanted), `reverb`/`hall`
(for dry), `distant`, `crowd`, `compilation`, `pack`, `multiple`, `sequence`, `demo`.
On Freesound use `-term` in `query` (e.g. `whoosh -music -voice`).
