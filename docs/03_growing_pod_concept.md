# Growing Pod network: concept and threat model

As of 22 December 2026. A study only: no code, no real listings and no money moved.

Start with cash at pickup and invitation-only listings among neighbors who know each other. Add test payments later, and real digital payments only after legal review. The earlier peer-to-peer marketplace OpenBazaar shows that the technology is not the hard part. Finding enough local buyers is.

## How it would work

1. The owner marks surplus on the Growing Pod app, such as 2 kg of tomatoes picked today.
2. The app shows a draft. Nothing is published until the owner approves it.
3. Neighbors see the crop, amount, harvest date, price and a rough area of about 1 km or more.
4. A neighbor reserves. The owner accepts, and only then does the neighbor get the pickup place, in an encrypted message.
5. They meet, inspect the food and settle.

## Kept apart from the machine

The marketplace must never be able to command dosing.

| Layer | Rule |
|---|---|
| Where it runs | A separate small computer or phone. Not the controller, and preferably not the machine screen |
| Data out | A one-way export file: crop, harvest date and batch number. No recipe, address or live sensor data |
| Data in | None. The controller has no command for it |
| Failure | Unplugging the marketplace changes nothing in the machine |

## Listing network

Four open options were compared. The ratings are judgment, based on the pages under Sources.

| | Nostr (NIP-99 listings) | ActivityPub (FEP-0837) | AT Protocol | p2panda |
|---|---|---|---|---|
| Type | Many simple relays | Federated servers | Hosted accounts, shared index | Peer to peer |
| Ready for listings | Yes, a listing format exists, marked draft | Yes, a draft in use by Flohmarkt and Mitra | No common produce format found | Would have to be built |
| Works offline | Drafts yes, sending later | Server must be up | Server must be up | Best: can sync nearby devices |
| Moderation | Each relay sets rules | Best: server owner decides | Good: separate labeling services | Each group decides |
| Spam resistance | Weak on open relays, good on a private one | Good on a small server | Fair | Good in closed groups |
| Privacy | Listings are public | Depends on the server | Records are public. Private spaces are in beta | Encrypted groups |
| Payment | Outside the format | Link to an outside payment | Outside | Outside |

**Recommendation.** Use one small community server with the FEP-0837 format, run by a garden club or food co-op, with invitations. It has the clearest moderation, and people already understand it. Watch p2panda for off-grid use without internet. The [Open Food Network](https://openfoodnetwork.org/) is worth a trial first, because it is existing open-source software for local food sales and may remove the need to build anything.

## Payment

| | Cash at pickup | Bitcoin Lightning | Dollar stablecoin (USDC) |
|---|---|---|---|
| Fee | None | Small routing fee, plus channel costs | About $0.001 a payment at one service after 1,000 free a month |
| Price swings | None | High | Low, but it depends on the issuer |
| Refund | Hand the money back | Send a new payment | Send a new payment. Settled payments are final |
| Hold until pickup | Natural | Possible with hold invoices, but only for hours | Needs a smart contract and an audit |
| Ease of use | Best | Needs a wallet that can receive | Needs a wallet |
| Tax records | Simple income | Property: value at receipt, then gain or loss | Treated as property too |
| Works without internet | Yes | No | No |

Lightning hold invoices look like escrow but are a poor fit. LND's default hold is about 6.7 hours, and long holds tie up other people's funds and can force channels to close.

**Recommendation.** Cash first. If digital payment is added, the buyer pays the seller's own wallet at the moment of pickup, so no escrow is needed. The project must never hold money, private keys or a pooled wallet. Try it only on test networks, such as a local Lightning test network and USDC on Base Sepolia. Check the setting: one payment service uses real money by default.

## Trust

| Problem | Answer |
|---|---|
| Fake listing | Invitation by a known member, new-member limits, no payment before pickup |
| Buyer or seller does not appear | A simple record of kept and missed pickups, visible to members |
| Dispute | Inspect before paying. The server's organizers decide on membership, not on money |
| Old produce | Harvest date is required, and listings expire by themselves |
| Recall | Each listing carries a batch number. The seller can notify everyone who collected that batch |
| Dosing logs as proof | Useful to the grower. A log does not prove that food is safe, and the listing must not claim it does |

## Threat model

| Threat | Harm | Likelihood | Protection | What remains |
|---|---|---|---|---|
| Listing reveals the home | Theft or stalking | High | Rough area only, place sent after acceptance, photo location data removed | The buyer knows the address after pickup. Offer a public meeting place |
| Pattern shows when a family is away | Burglary | Medium | No live sensor data, no schedule, delayed posting | Regular pickups still show habits |
| Attack on the machine through the app | Crop loss | Medium | Separate device, one-way data, no command path | Someone with hands on both devices |
| Stolen account key | False listings | Medium | Backup key, a way to cancel the old key | Nostr has no simple key replacement |
| Spam and scams | Lost trust | High on open networks | Invitations, limits, organizers | Organizer workload |
| Fake payment screen | Lost produce | Medium | Seller checks their own wallet | Human error |
| Unsafe food | Illness | Low but serious | Harvest date, washing advice, recall notice | Real food-safety practice is needed |
| Illegal goods listed | Legal trouble | Medium | Fresh produce categories only, removal by organizers | A forked version can ignore the rules |
| Published data cannot be erased | Lasting privacy loss | High on public networks | Publish little, use a private server | Copies may remain |

OpenBazaar is the warning. A Carnegie Mellon study saw about $86,000 of visible sales in 14 months, over 70 % of it illegal drugs, and most users left within a day.

## Law to review with a professional

This is a list of questions, not legal advice. Rules were read for the United States and Oregon only.

| Subject | Place | What the page says | Ask a professional |
|---|---|---|---|
| Selling your own fresh produce | Oregon | ORS 616.683 exempts farm direct marketers from food establishment licensing for fresh fruit, vegetables and herbs. Internet sales to people in Oregon can qualify | Does a home greenhouse count? What about mixing produce from several growers? |
| Selling for others | Oregon | The state guide says fresh produce cannot be sold on consignment. The statute discusses consignment | Which is current? Never take ownership or hold stock until this is clear |
| Produce safety | United States | FDA's rule does not cover farms with average produce sales of $25,000 or less, adjusted from 2011 | Confirm the current amount and records needed |
| Handling money | United States | FinCEN guidance, as summarized by a law firm: a platform that only lets people post offers, and that settles elsewhere, is not a money transmitter. A payment processor is | Does any app feature cross that line? |
| Handling money | Oregon | ORS 717 licenses money transmission. No exemption for a marketplace was found | Is a license needed for any payment feature? |
| Stablecoins | United States | The GENIUS Act takes effect by 18 January 2027. Its detailed rules were still proposals | Recheck before launch |
| Income tax | United States | IRS treats digital assets as property. Produce sold for them is income at market value | Records for small sales |
| Sales tax, zoning, water rights, scales | State, county, city | Not researched | All of it |
| Consumer and privacy rules | Every place with users | Not researched | Terms, refunds, data removal |
| Other states and countries | | Not researched | Before inviting users there |

## Next step

Run a paper trial for one season: five to ten neighbors, a shared list and cash. If fewer than half of the listings are collected, software will not fix it.

## Sources

Opened on 22 December 2026. Some pages were read from recent stored copies.

- Listings: [NIP-99](https://nips.4rs.nl/nips/99), [FEP-0837](https://fediverse.codeberg.page/fep/fep/0837/), [AT Protocol permissions](https://atproto.com/specs/permission), [p2panda](https://p2panda.org/)
- OpenBazaar: [Carnegie Mellon CyLab](https://cylab.cmu.edu/news/2020/02/11-open-bazaar.html), [CoinDesk interview](https://www.coindesk.com/openbazaar-co-founder-explains-why-web-3s-answer-to-ebay-folded-its-tents)
- Payment: [Bitcoin Optech on hold invoices](https://bitcoinops.org/en/topics/hold-invoices/), [Spark on hold limits](https://www.spark.money/research/lightning-hodl-invoice-conditional-payment), [x402 questions and answers](https://docs.cdp.coinbase.com/x402/support/faq)
- Food law: [ORS 616.683](https://oregon.public.law/statutes/ors_616.683), [Oregon farm direct guide](https://www.oregon.gov/ODA/Documents/Publications/FoodSafety/FarmDirectMarketingAgProducts.pdf), [FDA exemptions](https://www.fda.gov/food/food-safety-modernization-act-fsma/exemptions-relevant-produce-farms-under-produce-safety-rule-and-food-traceability-rule)
- Money and tax: [Sidley summary of the FinCEN guidance](https://www.sidley.com/ja/insights/newsupdates/2019/05/fincen-updates-guidance-regarding-convertible-virtual-currencies), [ORS 717](https://www.oregonlegislature.gov/bills_laws/ors/ors717.html), [GENIUS Act status](https://tazapay.com/blog/genius-act-one-year-later-stablecoin-rules-2026), [IRS digital assets](https://www.irs.gov/filing/digital-assets)

The Nostr message encryption specification and the original FinCEN document could not be opened, so nothing here relies on them. The comparison of offline use and moderation is judgment.
