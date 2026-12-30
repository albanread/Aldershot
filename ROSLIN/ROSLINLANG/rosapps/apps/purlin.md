# !Purlin

!Purlin provides 198 standard engineering calculations for beams, columns, cables, trusses, soil, water, surveying, concrete, steel and timber, and for costs and loans. You type your numbers and it shows the answer, a drawing, and an explanation that uses those numbers. It works without a network.

**It is for learning and checking only.** The answers omit much that a real design must have, such as safety factors, unusual loads and what the law requires. A real design needs a qualified engineer and the current code.

## The first five minutes

1. Open `Apps.Tools` and double-click !Purlin. Its window opens showing the first calculation in the list.
2. Type `sag` in Find. The list now shows the calculations about things that sag.
3. Click on **Beam with an even load**. The form contains example numbers, and the results are below.
4. Change the span from 5 to 10. The moment becomes four times as large, and the sag sixteen times.
5. Scroll down the explanation. It shows why, with your numbers in every step.

![A calculation, with its form, its drawing, its results and the start of its explanation](../pictures/purlin-01.jpg)

## Common tasks

### Finding a calculation

The list has every calculation under the heading of its category. Click on a heading, such as **Timber (9)**, to see that category alone, or choose it from Category. **All categories** restores the whole list.

If you know what you are looking for, type one or more words in Find. Each word must begin a word in the calculation's name, its category, the sentence that describes it, or a list of other words for the same thing. For example, `retaining wall`, `manning` and `rebar` all find what you would expect. The calculations with your words in their names come first. Press Return to open the first one.

### Typing your numbers

Use a point for decimals, and no commas: `4.5`, `12000`, `1.2E6`. When a number cannot be used, a few words beside the field explain why, and no answer is shown until you correct it.

**Example values** restores the example. Each calculation keeps the numbers you gave it until you quit.

### Working in feet and pounds

Choose **US customary** from Units. Your numbers are converted, and so are the results. The steps in the explanation stay in SI units, with your numbers converted for them.

### Reading the explanation

Each explanation has four parts:

- **What it is for**
- **Where the formula comes from**, from the principle, with every letter explained
- **With your numbers**, one step at a time
- **What it assumes**, and where it stops being true

Read the last part before you use an answer. Blue words lead to another calculation, for example from a beam's moment to the stress in its section.

### Looking up a strength or a load

!Purlin contains no tables from design codes or manufacturers. When a calculation needs such a value, it asks you for it, and the explanation states who can supply it: the mill certificate, the timber's grade, the current loading code.

### Keeping a calculation

Press Menu over the window and go to **Save sheet**. The file contains your numbers, the results and the working. It is a Markdown file, so [!Draft](draft.md) can open and print it.

### Adding one of your own

A calculation is a single text file, and nothing needs to be compiled. Open the application's directory (hold Shift and double-click !Purlin) and read `Adding`. It contains a complete example that you can copy.

Put your file in `Purlin.Calcs` in your Choices, and start !Purlin again.

A formula in a file can do arithmetic and nothing else, so a calculation from somebody else cannot harm your files. Its answers may still be wrong, however, so check them.

## The calculations

| Category | Calculations |
|---|---|
| Beams: loads and supports | Beam with an even load; Beam with one load; Cantilever; Beam over three supports; Beam built in at both ends; Two wheels on a bridge; Beam with a triangular load; Beam that runs on past its support; Beam on soft ground all along; Beam struck by a falling weight; Footbridge that swings with steps; Beam over a door in a wall; Shelf that sags more each year; Plank on two trestles; Long shelf on many brackets |
| Beams: shape and parts | Stress in a rectangular beam; Wooden beam with steel plates; Beam with a hole cut through it; Beam twisted by a load at its edge; Beam held up by a rod below it; Crane hook, a beam that is curved; Beam that is thicker at its middle |
| Columns: how they buckle | Buckling of a slender column; Column pushed and bent at once; Post held at its foot only; Two bars tied together by lacing; Pole that gets thinner to its top; Column held half-way up; Tower that buckles by its own weight; Column that is thick below a step; Row of columns on one brace; Thin wall loaded off its middle |
| Columns: loads and parts | Load collected by a column; Base plate under a column; Column loaded off both centre lines; Short concrete column with its steel; Steel tube filled with concrete; Steel column in a fire; Post in a socket of concrete; Stack of cardboard boxes |
| Cables and ropes | Hanging cable; Cable with one heavy load; Guy ropes of a mast; Suspension bridge with a stiff deck; Wire on poles, cold and hot; Cloth or net in the wind; Tent pole and its ropes in a gust; Swing on the branch of a tree; Clothes line and its hooks |
| Frames and arches | Simple roof truss; Arch with three hinges; Portal frame pushed sideways; Stand with three legs; Bracket of two bars on a wall; Ring pulled at two points; Dome of bricks and its ring; Ladder against a wall |
| Foundations | Pressure under a base; Pressure below a loaded area; Settlement of clay; How fast clay settles; Load shared by a group of piles; Two footings joined by a beam; How far a pile sinks under its load; Does a machine shake the ground?; Leaning tower on soft ground; Pit whose floor rises; Round tank and the dish below it; Post in the ground, pushed at its top; Footing near the edge of a bank; Floor slab under a truck's wheel; Raft of concrete below a house |
| Ground and slopes | Pressure deep in the ground; What is in a soil sample; Will a long slope slide?; Bank of clay that slips on a circle; Will a trench in clay stay open?; Water rising through sand; Water that creeps under a dam; Slope where water comes out; Tunnel in firm ground; Stone that rolls down a slope; Heap of earth beside a trench |
| Walls that hold soil | Push of soil on a wall; Will a retaining wall stand?; Wall with water behind it; Sheet pile wall held by the ground; Push of two kinds of soil; Wall held back by a rod; Bank held by strips of cloth; Sandbags against a flood; Wall of stones in baskets |
| Water: lakes, rain and wells | Water against a gate; Rain running off land; Well in sand; Pond that evens out a storm; Will it float upright?; Ditches that drain wet land; Waves from the wind on a lake; Water that swings to and fro; Ship lock that fills with water; Bucket with a tap and a hole |
| Water: streams and drains | Flow in an open channel; Drain that runs part full; Flow over a weir; Jump in a fast stream; Power from a falling stream; Flow through a culvert under a road; Flow under a gate held partly open; Water that backs up behind a weir; Flood that goes down a river; River held back by a bridge; Drain in the gutter of a street; Gutter below a roof in a cloudburst |
| Pipes and tanks | Friction in a full pipe; Power to pump water; Pipe that narrows and rises; Time to empty a tank; Two pipes side by side; Knock in a pipe when a valve shuts; Three tanks joined by pipes; Siphon over a bank; Air vessel that softens the knock; Pipe buried below a road; Hot pipe with a wrapping; Pipe hung between supports; Two pumps: in line or side by side; Hot water on its way to the tap; Hose with many small holes |
| Surveying | Distance and bearing; Height from an angle; Area of a plot from its sides; Four sides that should close; Height carried by levelling; Three known points and two angles; Tape put right for heat and sag; Distance round a lake by triangles; How far can you see?; Photograph from the air; Which way is north, by the sun?; Right angle set out with a tape |
| Roads and earthworks | Setting out a road curve; Volume of a cutting; Road over a hill or through a dip; Earth from a cutting to a bank; Water in a reservoir, from contours; Bend that begins gently; Heap of gravel or sand; Road that lorries wear out; How long until a car stops? |
| Concrete | Quantities for a concrete mix; Reinforced concrete beam; Area and weight of steel bars; Steel that a concrete beam needs; T-shaped concrete beam; Prestressed concrete beam; Floor slab held on four sides; How wide a crack opens; How warm thick concrete gets; Concrete that dries, and its steel; Flight of stairs in concrete; Wall of a round concrete tank; Wet concrete against its boards |
| Steel | Flat steel tie; Movement with temperature; Bolts in shear; Stiffness of an I-shaped section; Weld with its load to one side; Twist of a shaft or tube; Pipe or tank under pressure; When a steel beam gives way for good; Spring wound from a wire; Bolts tightened, and then pulled; Plates joined edge to edge; Bar that is bent to and fro |
| Timber | Timber floor joist; Timber on its support; Purlin on a sloping roof; Timber post; Beam of boards nailed together; Two pieces joined by nails or bolts; Beam of boards bent to a curve; Shed roof with a drift of snow; Strongest beam from a round log |
| Money | Cheaper to buy, or cheaper to run?; Repaying a loan; When does a saving pay for itself?; Rent it or buy it?; Saving up for what will wear out; Do it now, or wait?; How many to order at a time; How thick should the insulation be?; Two jobs, and money for one; Three offers: which is cheapest?; Is a battery at home worth it?; How many spare parts to keep?; Large pack or small one?; Road paid for by four neighbours |

Each calculation was tested against answers obtained by a second method.

### Which one do I need?

| Your question | Calculations to use, in order |
|---|---|
| Is this steel beam strong and stiff enough? | Stiffness of an I-shaped section, then Beam with an even load |
| How do I design a small retaining wall? | Push of soil on a wall, then Will a retaining wall stand?, then Steel that a concrete beam needs |
| May I build a wall without concrete? | Wall of stones in baskets |
| How near to the edge may I build? | Footing near the edge of a bank |
| What will heavy rain do to my wall? | Push of soil on a wall, then Wall with water behind it |
| Will this road flood? | Rain running off land, then Flow through a culvert under a road |
| Does this bridge make the flood worse? | Flow in an open channel for the depth of the river, then River held back by a bridge |
| How thick must this floor be, and where does its steel go? | Floor slab held on four sides, then Steel that a concrete beam needs |
| Will the lift truck crack the floor of my hall? | Floor slab under a truck's wheel |
| How do I make stairs of concrete? | Flight of stairs in concrete, then Area and weight of steel bars |
| Will these boards hold the wet concrete? | Wet concrete against its boards |
| May I cut a hole in this joist for a pipe? | Timber floor joist, then Beam with a hole cut through it |
| Why does my bookshelf hang, and will it get worse? | Shelf that sags more each year |
| Which bracket of my shelf will come off first? | Long shelf on many brackets |
| Why is this beam thick at its middle? | Beam that is thicker at its middle |
| Where do I put the trestles below my plank? | Plank on two trestles |
| How high may I stack these boxes? | Stack of cardboard boxes |
| What beam can I saw from this tree? | Strongest beam from a round log, then Timber on its support |
| Will the carport stand the snow? | Shed roof with a drift of snow |
| How large a pond keeps my car park from flooding the stream? | Rain running off land, then Pond that evens out a storm |
| Where on the map am I? | Three known points and two angles, then Distance and bearing to walk on from there |
| I have no compass. Where is north? | Which way is north, by the sun? |
| Will my raft turn over when everybody runs to one side? | Will it float upright? |
| How do I dry out a wet field? | Ditches that drain wet land, then Drain that runs part full for the pipe that takes the water away |
| Why do the last plants get no water? | Hose with many small holes |
| How many bolts does this wooden joint need? | Two pieces joined by nails or bolts |
| My column stands at the edge of my land. What can it rest on? | Pressure under a base, then Two footings joined by a beam |
| How large must a drain be? | Rain running off land, then Drain that runs part full |
| Why is the bottom of my street always under water? | Drain in the gutter of a street for each drain on the way down |
| Why does my gutter run over? | Gutter below a roof in a cloudburst |
| Will this post carry a load on a bracket at its side? | Buckling of a slender column, then Column pushed and bent at once |
| How long does a steel column stand in a fire? | Steel column in a fire |
| What does a pitched roof need? | Purlin on a sloping roof, then Simple roof truss, then Timber post for each part that is pushed |
| How far will a building sink into soft clay? | Pressure deep in the ground, then Pressure below a loaded area, then Settlement of clay |
| How long will it go on sinking? | Settlement of clay, then How fast clay settles |
| What will the ground do below my water tank? | Round tank and the dish below it |
| Will this soft ground carry a house? | Raft of concrete below a house, then Settlement of clay |
| How much steel does the wall of a round tank need? | Wall of a round concrete tank |
| Is it safe to dig below the water level? | Water rising through sand, then Well in sand to lower the water |
| How thick must the post of a sluice gate be? | Water against a gate, then Beam with a triangular load, then Stiffness of an I-shaped section |
| How much water does this stream carry? | Flow over a weir |
| How large is this field? | Area of a plot from its sides |
| Is this corner square? | Right angle set out with a tape |
| How many lorries will take this heap away? | Heap of gravel or sand |
| How long will this road last? | Road that lorries wear out |
| Can I stop in time? | How long until a car stops? |
| Is the better pump worth its price? | Power to pump water for each pump, then Cheaper to buy, or cheaper to run? |
| Should I keep a spare one? | How many spare parts to keep? |
| Is the family pack a bargain? | Large pack or small one? |
| Who pays how much for our road? | Road paid for by four neighbours |
| Would a second pump help? | Two pumps: in line or side by side |
| I have three offers. Which do I take? | Three offers: which is cheapest? |
| How do I make an old floor beam stiffer? | Timber floor joist, then Wooden beam with steel plates, or Beam held up by a rod below it |
| What are the weights of this soil? | What is in a soil sample, then Pressure deep in the ground |
| Was this plot measured well? | Four sides that should close |
| How much power would this stream give me, and is it worth it? | Flow over a weir, then Power from a falling stream, then When does a saving pay for itself? |
| How do I hold up the side of a pit? | Push of soil on a wall, then Sheet pile wall held by the ground, or Wall held back by a rod if it is deep |
| Where may I put the earth from this trench? | Heap of earth beside a trench, then Will a trench in clay stay open? |
| How do I make a steep bank with no concrete? | Push of soil on a wall, then Bank held by strips of cloth |
| Why does this bank slide after rain, and would a drain help? | Will a long slope slide?, then Slope where water comes out |
| Can a stone from that cliff reach my house? | Stone that rolls down a slope |
| How far down will this wire hang in summer? | Wire on poles, cold and hot |
| How high must the bank of my lake be? | Waves from the wind on a lake |
| How do I hang a heavy sign on a wall? | Bracket of two bars on a wall, then Buckling of a slender column for the lower bar |
| Is this ladder safe to climb? | Ladder against a wall |
| How deep must my fence posts go? | Cloth or net in the wind for the push, then Post in the ground, pushed at its top |
| How deep does this post stand in its concrete? | Post in a socket of concrete |
| Will my tent stay up tonight? | Cloth or net in the wind for the pull, then Tent pole and its ropes in a gust |
| Will this branch hold a swing? | Swing on the branch of a tree |
| How strong must the hooks of my awning be? | Cloth or net in the wind |
| Why did the hook of my clothes line come out? | Clothes line and its hooks |
| Will this beam hold if something drops on it? | Beam with one load, then Beam struck by a falling weight |
| How long will this weld last below a machine that shakes? | Bar that is bent to and fro |
| Will my footbridge bounce? | Beam with an even load, then Footbridge that swings with steps |
| May I put a door in this brick wall? | Beam over a door in a wall, then Stiffness of an I-shaped section |
| Can this brick wall carry another floor? | Thin wall loaded off its middle |
| May I take this slanting bar out of my shed? | Row of columns on one brace |
| Will my weir flood the field upstream? | Flow over a weir, then Water that backs up behind a weir |
| How do I empty a pond with no pump? | Siphon over a bank |
| What happens to my pipe when the pump stops? | Knock in a pipe when a valve shuts, then Air vessel that softens the knock |
| Can lorries drive over this pipe? | Pipe buried below a road |
| How far apart do I put the brackets of a pipe? | Pipe hung between supports |
| When will the flood reach us? | Flood that goes down a river |
| How many sandbags do I need? | Sandbags against a flood |
| How do I measure across a lake? | Distance round a lake by triangles |
| From how far can my lighthouse be seen? | How far can you see? |
| How high should I fly my camera? | Photograph from the air |
| How long will the water behind a dam last? | Water in a reservoir, from contours |
| What will this loan cost me? | Repaying a loan |
| How much should I save for the next roof? | Saving up for what will wear out |
| Must I mend the roof this year? | Do it now, or wait? |
| How many filters should I buy at once? | How many to order at a time |
| How much insulation is worth buying? | How thick should the insulation be?, then When does a saving pay for itself? |
| Should I buy a battery for the house? | Is a battery at home worth it? |
| How much heat does this pipe waste? | Hot pipe with a wrapping |
| Why do I wait so long for hot water? | Hot water on its way to the tap |
| I have money for one of two repairs. Which? | When does a saving pay for itself? for each, then Two jobs, and money for one |
| Should I buy this house, or rent it? | Rent it or buy it?, then Repaying a loan |

## If something goes wrong

- **"These numbers have no answer."** Each number is valid, but together they produce a result that is impossible or too large to work with. Look for a number in the wrong unit, such as metres where the form says mm.
- **"There is a mistake in this calculation's file."** The file is one that you or somebody else wrote. The message reports what was not understood.
- **"More than this drain can carry", "It tips over" and similar words beside a field.** The numbers describe something that would fail, so there is no answer to show. Change that number.
- **Your calculation is not in the list.** It needs a `title` line. If its title is the same as one already in the list, the first is kept.
