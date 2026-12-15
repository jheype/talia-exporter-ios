#!/usr/bin/env python3
"""Scene plans for the iOS tutorials (frames from the 1.2.0 PNG pack). Writes <name>.json specs."""
import json, os

ROOT = '/home/claude/ios-tut/src/shots'
PILL = {'rect': [30, 1443, 730, 1582], 'radius': 69, 'pad': 34}
FAB = {'rect': [633, 1355, 731, 1425], 'radius': 35, 'pad': 10, 'to_bottom': False}


def S(frame, y, box, caption, narration, **kw):
    d = {'frame': frame, 'y': y, 'box': box, 'caption': caption, 'narration': narration}
    d.update(kw)
    return d


def spec(name, title, chip, nxt, folder, scenes, **kw):
    sp = {'frames_dir': os.path.join(ROOT, folder), 'title': title, 'kicker': 'TALIA APP TUTORIAL',
          'chip_label': chip, 'next': nxt, 'gap': 0.35, 'scenes': scenes}
    sp.update(kw)
    for sc in sp['scenes']:
        sc.setdefault('speech', round(len(sc['narration'].split()) / 2.6, 2))
    json.dump(sp, open(f'{name}.json', 'w'), indent=1)
    open(f'{name}_narration.txt', 'w').write('\n\n'.join(s['narration'] for s in scenes) + '\n')
    return sp


SP = '03-01-01-sales-performance.png'
SP2 = '03-01-02-sales-performance.png'
SP3 = '03-01-03-sales-performance.png'
SP4 = '03-01-04-sales-performance.png'
SP5 = '03-01-05-sales-performance.png'
sales = spec('sales', 'Sales performance', 'SALES', 'Browse your inventory', '03-Analytics', [
    S(SP, 0, [2, 0.8, 96, 10.5], 'Sales performance at a glance.',
      'Sales performance shows how your business is selling. Choose the period at the top: seven days, thirty days, ninety days, month to date or year to date.'),
    S(SP, 0, [3, 13, 94, 38.5], 'Revenue for the period.',
      'The main chart shows your revenue for the period, with the previous period underneath for comparison.'),
    S(SP, 0, [75, 1.6, 23, 4.6], 'Tap All Team to filter.',
      'Tap All Team to see the figures for one person.', tap=[86, 4], tap_delay=0.6),
    S('03-02-01-filter-the-team.png', 0, [3, 64, 94, 24], 'Filter by team member.',
      'Pick a team member, or keep the whole team.', enter='sheet'),
    S(SP, 0, [6, 14.8, 88, 4.2], 'Switch to sales volume.',
      'Tap Sales volume to count sales instead of revenue.', enter='sheet_close', sheet_top=63.5,
      tap=[70, 16.8], tap_delay=0.5),
    S('03-03-01-sales-volume.png', 0, [3, 13, 94, 38.5], 'Eight sales this period.',
      'Now the chart counts sales: eight in the last thirty days, up on the period before.', enter='fade'),
    S('03-03-01-sales-volume.png', 0, [3, 53, 94, 13.5], 'Gross margin and average sale.',
      'Below, gross margin and average sale, each compared with the previous thirty days.'),
    S(SP2, 695, [3, 0.5, 94, 39], 'Time and sales: each sale against trade.',
      'Time and sales compares your latest sales with the current trade price: above, at or below.'),
    S('03-04-01-compare-with-trade.png', 450, [3, 44, 94, 34.5], 'Only the sales made above trade.',
      'Choose Above to keep only the sales made above trade. Clear trade filter brings back the whole list.'),
    S('03-05-01-time-to-sell.png', 420, [3, 47.5, 94, 16.5], 'Tap a sale for its details.',
      'Tap a sale to see what it sold for, how long it took to sell, and the trade price it was compared with.',
      enter='fade', tap=[50, 50], tap_delay=-0.2),
    S('03-05-01-time-to-sell.png', 420, [3, 82, 94, 17.5], 'Stock value and money outstanding.',
      'Business snapshot shows the value of your stock and the money still owed to you.'),
    S(SP2, 695, [3, 62, 94, 38], 'Net profit, stock value or revenue over time.',
      'Financial history charts net profit, stock value or revenue over time.'),
    S(SP3, 1390, [3, 32.5, 94, 32.5], 'Your best clients this month.',
      'Client analytics ranks your clients by what they spent this month.'),
    S(SP4, 2085, [3, 62, 94, 38], 'Average prices by brand, against trade.',
      'Market analytics follows the average price for each brand, matched against trade.'),
    S(SP5, 2779, [3, 72, 94, 28], 'Top performers on your team.',
      'And top performers shows who on your team sold the most.'),
])

INV = '04-01-01-stock-list.png'
INV2 = '04-01-02-stock-list.png'
inv_kw = dict(fixed_top=18.5, bar=[PILL, FAB])
browse = spec('inventory', 'Inventory', 'INVENTORY', 'Import stock from a CSV', '04-Inventory', [
    S(INV, 0, [4, 6.6, 91.5, 5], 'Search your stock, or open Filters.',
      'Inventory lists every watch in your stock. Search by brand, model or reference to find one quickly.', **inv_kw),
    S(INV, 0, [4, 18.6, 91.5, 4.6], 'Inventory, valuations, repairs, accessories.',
      'The tabs switch between your inventory, valuations, repairs and accessories.', **inv_kw),
    S(INV, 0, [4, 24.6, 91.5, 18.3], 'Your stock, even without signal.',
      'Watches you have viewed are saved for seven days, so you can check them without signal. Download for offline saves the full list.', **inv_kw),
    S(INV, 0, [4, 43.9, 91.5, 8.3], 'Stock, value and what is available.',
      'The summary shows how many watches you hold, their value and how many are available.', **inv_kw),
    S(INV2, 309, [4, 23.2, 92, 14.6], 'Price, cost and days in stock.',
      'Each watch shows its asking price, what it cost, its status and how many days it has been in stock.', **inv_kw),
    S(INV2, 309, [74, 6.6, 21.5, 5], 'Tap Filters.',
      'Tap Filters to narrow the list.', tap=[85, 9.1], tap_delay=0.5, **inv_kw),
    S('04-02-01-stock-filters.png', 0, [3, 22, 94, 39.5], 'Status, condition, type and more.',
      'Filter by status, condition, type, ownership, who bought it, and when it was bought or sold. Tap Done to apply.',
      enter='sheet'),
    S(INV, 0, [4, 52.7, 46, 3], 'Tap the sort line to reorder.',
      'To change the order, tap the sort line above the list.', enter='sheet_close', sheet_top=15,
      tap=[22, 54.2], tap_delay=0.9, **inv_kw),
    S('04-03-01-sort-stock.png', 0, [3, 49.5, 94, 38.5], 'Sort by age, date or price.',
      'Sort by brand, days in stock, date added, asking price or purchase price.', enter='sheet'),
    S('04-09-01-watch-actions.png', 0, [3, 60.5, 94, 33.5], 'Press and hold a watch for actions.',
      'Press and hold any watch for quick actions: view details, log a sale, edit, share a photo or mark it reserved.',
      enter='sheet'),
])

csv_ = spec('import_csv', 'Import stock', 'IMPORT', 'Add a watch from the catalogue', '04-Inventory', [
    S(INV, 0, [82, 81.6, 15, 5.8], 'Press and hold the plus button.',
      'To import stock, press and hold the plus button.', tap=[89.7, 84.5], tap_delay=0.9, hold=True, **inv_kw),
    S('04-05-01-quick-add.png', 0, [3, 72, 94, 23.5], 'Quick add: add, photograph or import.',
      'Quick add lets you add a watch, take a quick photo, or import a CSV file.', enter='sheet'),
    S('04-05-01-quick-add.png', 0, [3, 89.3, 94, 5], 'Tap Import CSV.',
      'Tap Import CSV.', tap=[30, 91.7], tap_delay=0.3),
    S('04-06-01-import-stock.png', 0, [3, 14.8, 94, 45], 'Choose a CSV file or paste it in.',
      'Choose a CSV file, or paste the rows in. Brand and model are required. Reference, year, prices and the rest are optional.',
      enter='sheet'),
    S('04-06-01-import-stock.png', 0, [3, 62.4, 94, 3.8], 'A header row and at least one watch.',
      'You need a header row and at least one watch. Until then, the import button stays disabled.'),
    S('04-07-01-preview-inventory-csv.png', 0, [3, 39.6, 94, 18], 'Two watches pasted in.',
      'Here, two watches have been pasted in: a Rolex Daytona and a Patek Philippe Aquanaut.', enter='fade'),
    S('04-07-01-preview-inventory-csv.png', 0, [3, 62.5, 94, 15.6], 'The preview checks every row.',
      'The preview checks every row before anything is saved. Both rows are ready.'),
    S('04-07-01-preview-inventory-csv.png', 0, [3, 90.5, 94, 5], 'Tap Import 2 watches.',
      'Tap Import two watches.', tap=[50, 93], tap_delay=0.3),
    S('04-08-01-inventory-import-complete.png', 0, [3, 15.2, 94, 4], 'Two created, none skipped.',
      'Talia confirms the result: two created and none skipped. Import more, or tap Done.', enter='fade'),
])

if __name__ == '__main__':
    for n in ('sales', 'inventory', 'import_csv'):
        sp = json.load(open(f'{n}.json'))
        print(n, len(sp['scenes']), 'scenes, est', round(sum(s['speech'] for s in sp['scenes']), 1), 's speech')


# ---- Add a watch (tutorial 7 split in two) and manual entry (tutorial 8) ----
FOOT = {'rect': [0, 1456, 760, 1645], 'radius': 0, 'pad': 0}
wiz = dict(fixed_top=18.5, bar=[FOOT])
add1 = spec('add_watch_1', 'Add a watch · Part 1', 'ADD WATCH', 'Add a watch · Part 2', '05-Add-watch', [
    S('../04-Inventory/' + INV, 0, [82, 81.6, 15, 5.8], 'Tap the plus button.',
      'To add a watch, open Inventory and tap the plus button.', tap=[89.7, 84.5], tap_delay=1.2, **inv_kw),
    S('05-01-01-choose-ownership.png', 0, [5, 25.5, 90, 23.5], 'Owned or consignment?',
      'First, say how you acquired the watch: owned, because you bought it, or on consignment, when the client still owns it.',
      enter='sheet'),
    S('05-03-01-find-the-seller.png', 0, [3, 12, 94, 57], 'Find the seller, or add a new client.',
      'Next, find who you bought it from. Search your clients, or add a new one.', enter='fade'),
    S('05-02-01-seller-selected.png', 0, [5, 23, 90, 8], 'The seller is set.',
      'The seller is now set. Tap the card to change it.', enter='fade'),
    S('05-04-01-choose-staff-member.png', 0, [5, 20.5, 90, 39], 'Who logged it, and when.',
      'Optionally, choose which teammate logged the purchase, and the date it was bought. You can skip this step.', enter='fade'),
    S('05-05-01-choose-entry-method.png', 0, [5, 32.3, 90, 27.5], 'From the catalogue, or by hand.',
      'Choose how to add the watch: from the catalogue of more than sixty-two thousand watches, or by manual entry.',
      enter='fade', tap=[45, 38.5], tap_delay=3.0),
    S('05-06-01-look-up-a-reference.png', 0, [5, 28, 90, 11], 'Search the catalogue.',
      'Tap Search the catalogue, and type a brand, model or reference.', enter='fade', tap=[50, 33.5], tap_delay=0.4),
    S('05-07-01-find-a-catalogue-watch.png', 0, [3, 12.8, 94, 17.8], 'Type a reference, then pick the watch.',
      'Type the reference, then pick the matching watch.', enter='fade', tap=[50, 25], tap_delay=1.4),
    S('05-08-01-catalogue-reference.png', 0, [3.5, 28, 93, 15.6], 'Brand, model and reference, filled in.',
      'Talia fills in the brand, model and reference for you. Tap Change selection if it is not the right one.', enter='fade'),
    S('05-09-01-year-and-serial.png', 0, [3.5, 25.2, 93, 27.8], 'Year, serial and certificate number.',
      'Then add the year, the serial number and the Watch Register certificate number. All three are optional.', enter='fade'),
])

add2 = spec('add_watch_2', 'Add a watch · Part 2', 'ADD WATCH', 'Enter a reference manually', '05-Add-watch', [
    S('05-10-01-details-and-condition.png', 0, [5, 24.3, 90, 21.3], 'New or used?',
      'Now the details. Is the watch new, or used?', **wiz),
    S('05-10-01-details-and-condition.png', 0, [5, 48, 90, 41], 'Box and papers.',
      'Then say whether it comes with its original box, and with papers, such as a warranty card.', **wiz),
    S('05-10-03-details-and-condition.png', 577, [3, 38.5, 94, 37.5], 'Optional condition details.',
      'You can also record the box style, full links, white tag, and whether it has been polished.', **wiz),
    S('05-11-01-price-and-payment.png', 0, [3, 19.3, 94, 40.5], 'Currency, cost, asking and trade prices.',
      'On the price step, set the currency, what you paid, the asking price, and the trade asking price shown to other dealers.',
      enter='fade', **wiz),
    S('05-11-02-price-and-payment.png', 207, [3, 39, 94, 25.5], 'How you paid the seller.',
      'Optionally, record how you paid: cash, crypto or bank transfer.', **wiz),
    S('05-11-02-price-and-payment.png', 207, [3, 67, 94, 9], 'Listing it? A photo is needed.',
      'If you will list the watch on eBay, Chrono24 or the Talia marketplace, turn this on, and a photo becomes required.', **wiz),
    S('05-12-01-photo.png', 0, [3, 19.5, 94, 62], 'Take or choose photos.',
      'Take photos, or choose several from your library, and crop or rotate each one before uploading.', enter='fade'),
    S('05-13-01-notes.png', 0, [3, 19.5, 94, 15.5], 'Notes for your team.',
      'Add any notes, such as how the watch arrived.', enter='fade'),
    S('05-14-01-review-watch.png', 0, [3, 19.5, 94, 49.5], 'Review, then add to inventory.',
      'Review every detail, then tap Add to inventory.', enter='fade', tap=[50, 92.9], tap_delay=2.2),
    S('05-15-01-watch-added.png', 0, [3, 7.5, 94, 13], 'Added to inventory.',
      'The watch is now in your inventory.', enter='fade'),
    S('05-15-01-watch-added.png', 0, [3, 22.8, 94, 26.3], 'Send the purchase receipt.',
      'Now send the seller a watch purchase receipt: for e-signature, which is recommended, as a PDF by email, or open the PDF yourself.'),
    S('05-16-01-send-receipt-to-seller.png', 0, [3, 14.3, 94, 8.7], 'Email it to the seller.',
      "Check the seller's email address, then tap Send.", enter='fade', tap=[72.6, 92.9], tap_delay=1.9),
])

manual = spec('manual_entry', 'Enter a reference manually', 'MANUAL', 'Review consignment terms', '05-Add-watch', [
    S('05-05-01-choose-entry-method.png', 0, [5.5, 46.8, 89, 13], 'Not in the catalogue? Use Manual entry.',
      'If a watch is not in the catalogue, choose Manual entry on the watch selection step.', tap=[50, 51], tap_delay=2.6),
    S('05-18-01-manual-entry-brand.png', 0, [5, 25.5, 90, 8.5], 'Type the brand.',
      'Type the brand, such as Rolex, Patek Philippe or Audemars Piguet, then tap Continue.', enter='fade'),
    S('05-19-01-manual-entry-model.png', 0, [5, 25.5, 90, 8.5], 'Then the model.',
      'Then the model. Here, Cosmograph Daytona.', enter='fade'),
    S('05-20-01-manual-entry-reference.png', 0, [5, 25.5, 90, 8.5], 'Add the reference, or skip it.',
      'Finally, add the reference number if you have it, or tap Skip. The remaining steps are the same as adding from the catalogue.',
      enter='fade'),
])


# ---- Tutorials 9-11 ----
consign = spec('consignment', 'Consignment terms', 'CONSIGN', 'Register a piece of jewellery', '05-Add-watch', [
    S('05-01-01-choose-ownership.png', 0, [5.5, 38.2, 89, 10.6], 'Choose Consignment.',
      'When a client still owns the watch you are selling, choose Consignment.', tap=[45, 43.5], tap_delay=1.8),
    S('05-21-01-choose-consignor.png', 0, [5.5, 23, 89, 8], 'Who owns the watch.',
      'Then choose the consignment client: the person who owns the watch, and who will be paid when it sells.', enter='fade'),
    S('05-22-01-consignment-terms.png', 0, [5.5, 20, 89, 24.6], 'How is your cut priced?',
      "On the price step, choose how your cut is priced: a percentage of the sale, a flat fee, or the consignor's price, where you keep everything above it.",
      enter='fade'),
    S('05-22-01-consignment-terms.png', 0, [5.5, 45.8, 89, 10], 'Set your fee.',
      'Here, your fee is ten per cent of the sale price.', **wiz),
    S('05-22-02-consignment-terms.png', 343, [5.5, 48.8, 89, 6.8], 'See exactly what you keep.',
      'Talia shows exactly what you keep. At twenty-three thousand five hundred pounds, your cut is two thousand three hundred and fifty, and the consignor gets the rest.',
      **wiz),
    S('05-22-02-consignment-terms.png', 343, [5.5, 56.3, 89, 10.5], 'What the consignor paid, for reference.',
      'You can also note what the consignor originally paid. It is for reference only, and does not change your cut.', **wiz),
    S('05-23-01-review-consignment.png', 0, [5.5, 20, 89, 44.2], 'Review, then add to inventory.',
      'Review the details, then tap Add to inventory.', enter='fade', tap=[50, 93], tap_delay=2.0),
])

JW = dict(fixed_top=18.5, bar=[FOOT])
jewel = spec('jewellery', 'Register jewellery', 'JEWELLERY', 'Record a fully paid sale', '05-Add-watch', [
    S('05-05-01-choose-entry-method.png', 0, [50.5, 20.8, 43.5, 4.8], 'Choose Jewellery.',
      'To add a piece of jewellery, start adding stock as usual, then switch to Jewellery on the selection step.',
      tap=[72, 23], tap_delay=3.2),
    S('05-24-01-jewellery-piece.png', 0, [3.5, 24.5, 93, 27.5], 'What is the piece?',
      'Choose the type of piece, give it a title, and add the maker, or leave it blank if it is unsigned.', enter='fade'),
    S('05-25-01-jewellery-details.png', 0, [5, 24, 90, 22.5], 'New or used?',
      'Choose its condition: new, or used.', enter='fade', **JW),
    S('05-25-01-jewellery-details.png', 0, [5, 48.3, 90, 32.5], 'Metal, purity and weight.',
      'Add the metal, its purity, and the weight in grams.', **JW),
    S('05-25-02-jewellery-details.png', 338, [3.5, 45.3, 93, 39.5], 'The main stone.',
      'Then describe the main stone: the stone itself, its carat, colour, clarity and cut.', **JW),
    S('05-25-04-jewellery-details.png', 1013, [3.5, 22, 93, 54], 'Certificate, size and hallmark.',
      'Add any side stones, the lab certificate and its number, the ring size or length, and the hallmark.', **JW),
    S('05-26-01-jewellery-pricing.png', 0, [3.5, 19, 93, 39.5], 'Cost, asking and trade prices.',
      'Set the currency, what you paid, the asking price, and the trade asking price.', enter='fade', **JW),
    S('05-26-02-jewellery-pricing.png', 222, [4, 66, 92, 9.3], 'Listing it? Turn this on.',
      'Turn this on if you will list the piece on your website or the Talia marketplace. If not, a photo is optional.', **JW),
    S('05-27-01-jewellery-photo.png', 0, [3.5, 19.8, 93, 14], 'Photos are optional here.',
      'Because this piece will not be listed, photos are optional. You can still take or choose some.', enter='fade'),
    S('05-28-01-jewellery-notes.png', 0, [3.5, 19.8, 93, 15], 'Notes for your team.',
      'Add any notes, such as the presentation box it comes with.', enter='fade'),
    S('05-29-01-jewellery-review.png', 0, [3.5, 19.5, 93, 45.5], 'Review the piece.',
      'Review the piece. Add to inventory saves it to your stock.', enter='fade'),
], cuts=[6.36, 12.87, 16.14, 20.15, 27.26, 34.37, 40.05, 47.18, 53.14, 56.95])

ABAR = {'rect': [25, 1468, 735, 1576], 'radius': 54, 'pad': 20}
WP = dict(fixed_top=11.1, bar=[ABAR])
inspect = spec('inspect_watch', 'A watch and its photos', 'WATCH', 'Add a cost to a watch', '06-Watch', [
    S('06-01-01-watch-overview.png', 0, [3, 45, 94, 9.8], 'Open any watch from your inventory.',
      'Open any watch in your inventory to see everything about it in one place.', **WP),
    S('06-01-01-watch-overview.png', 0, [3, 58, 94, 16.5], 'Purchase, total cost, trade and retail.',
      'At the top: the purchase price, the total cost, the trade price and the retail price.', **WP),
    S('06-01-01-watch-overview.png', 0, [3, 76.3, 94, 3.8], 'Overview, photos, notes, documents and more.',
      'The tabs cover the overview, photos, notes, documents, e-signatures, sales and more.', **WP),
    S('06-01-01-watch-overview.png', 0, [3, 89.2, 94, 6.6], 'Log a sale, edit, send or add.',
      'The bar at the bottom stays with you: log a sale, edit, send, or add.', **WP),
    S('06-01-02-watch-overview.png', 538, [3, 26, 94, 22], 'Prices, serial, ownership and who bought it.',
      'The overview lists the details: prices, year, serial, ownership, stock number, and who it was bought from, and by.', **WP),
    S('06-01-02-watch-overview.png', 538, [3, 51.8, 94, 37], 'Specifications you can edit.',
      'Below are the specifications. Tap the pencil next to any field to edit it.', **WP),
    S('06-01-03-watch-overview.png', 1076, [3, 42, 94, 14.2], 'Cost breakdown.',
      'Cost breakdown shows the purchase price and the landed cost. Add records any extra costs.', enter='fade'),
    S('06-01-03-watch-overview.png', 1076, [3, 57.8, 94, 27.8], 'Polish, memo and Watch Register.',
      'You can send the watch for polish, lend it on memo, and record its Watch Register check.'),
    S('06-02-01-photos.png', 0, [3, 76.3, 94, 3.8], 'Tap Photos.',
      "Tap Photos to see the watch's pictures.", enter='fade', tap=[28, 78.1], tap_delay=0.3, **WP),
    S('06-02-02-photos.png', 272, [3, 51.4, 94, 33.5], 'Stock photos are your own record.',
      'Stock photos are your own record of the watch. Take a photo, or add some from your library.',
      tap=[25.6, 73.9], tap_delay=5.2, **WP),
    S('06-03-01-open-stock-photo.png', 0, [3, 9, 94, 85.5], 'View any photo full screen.',
      'Tap any photo to view it full screen.', enter='fade'),
    S('06-04-01-listing-photos.png', 211, [3, 58.3, 94, 15.8], 'Listing photos are what buyers see.',
      'Listing photos are what buyers see on the Exchange, eBay, Chrono24 and your website. Until you add some, listings use your stock photos.',
      enter='fade'),
])


# ---- Essentials: sale and client record ----
sale = spec('sale', 'Record a fully paid sale', 'SALE', 'Create a client record', '12-Log-sale', [
    S('12-01-01-transaction-type.png', 0, [6, 19, 88, 10.8], 'Choose Regular Sale.',
      "To log a sale, tap Log a sale in Home's quick actions, and choose Regular Sale.", tap=[50, 24.5], tap_delay=4.0),
    S('12-04-01-choose-a-watch.png', 0, [3.5, 19.5, 93, 9.6], 'Pick the watch.',
      'Then pick the watch you are selling from your stock.', enter='fade', tap=[50, 24], tap_delay=2.2),
    S('12-05-01-start-from-inventory.png', 0, [6, 25.6, 88, 10.8], 'Or start from the watch.',
      'You can also start from the watch itself, so it is already chosen. Choose Regular Sale and continue.',
      enter='fade', tap=[50, 30.8], tap_delay=4.6),
    S('12-07-01-choose-buyer.png', 0, [4, 12, 91.5, 20.2], 'Choose the buyer.',
      'Choose the buyer. Search your clients, or add a new one here.', enter='fade', tap=[50, 28.5], tap_delay=2.6),
    S('12-06-01-regular-sale-buyer.png', 0, [5.5, 31, 88.5, 12.2], 'Link the supplier or consignor.',
      'The buyer is set. Below, you can link the supplier or consignor the watch came from.', enter='fade'),
    S('12-08-01-regular-sale-pricing.png', 0, [4, 26.5, 92, 40], 'Price, currency and date.',
      'Enter the sale price, the currency and the date. Talia shows your landed cost, and your profit on the sale.', enter='fade'),
    S('12-09-01-regular-sale-payment.png', 0, [5.5, 24.6, 89, 38.6], 'Paid in full? Choose Paid.',
      'The buyer has paid in full, so choose Paid, and set the payment date. If they have only paid a deposit, choose Deposit instead.',
      enter='fade', tap=[50, 42.5], tap_delay=1.8),
    S('12-09-02-regular-sale-payment.png', 221, [4, 43.5, 92, 33], 'How they paid.',
      'Then choose how they paid. Turn on split payment if they used more than one method.', **JW),
    S('12-10-01-regular-sale-review.png', 0, [4, 19, 92, 58.5], 'Review, then Log sale.',
      'Check the review. The invoice due date defaults to thirty days after the sale. Then tap Log sale.',
      enter='fade', tap=[50, 93], tap_delay=5.4),
    S('12-13-01-sale-recorded.png', 0, [3, 80, 94, 17], 'Sale logged.',
      'The sale is logged. Send the invoice to your client now, customise it first, or view the sale.', enter='fade'),
])

CL = dict(fixed_top=24.2, bar=[FOOT])
client = spec('client_record', 'Create a client record', 'CLIENT', 'Create a watch invoice', '17-Clients', [
    S('17-01-01-client-list.png', 0, [81.5, 81.5, 15.5, 6.2], 'Tap + to add a client.',
      'To add a client, open Clients from the menu at the bottom right, then tap the plus button.',
      tap=[89.5, 84.5], tap_delay=4.4),
    S('17-08-01-new-client-type.png', 0, [5.5, 31.5, 89, 36.5], 'Who are you adding?',
      'Choose who you are adding: a consumer, a dealer or supplier, or a company buying for itself. Here, a consumer.',
      enter='sheet', tap=[50, 37], tap_delay=5.6),
    S('17-09-01-new-consumer.png', 0, [4, 25, 92, 49.5], 'Name, email and phone.',
      'Enter their first and last name, email and phone. A nickname is optional.', enter='fade'),
    S('17-09-02-new-consumer.png', 352, [4, 35.4, 92, 30.1], 'Website, Instagram and ID.',
      'You can also add their website, Instagram handle, and passport or ID number.', **CL),
    S('17-10-01-add-postal-address.png', 607, [4, 37.8, 92, 33.2], 'Their postal address.',
      'Open Address to add their street, city, postcode and country.', enter='fade'),
    S('17-11-01-additional-client-details.png', 1054, [4, 27, 92, 49], 'More details.',
      'Under More details, set their tier, preferred brands, last contact date, tags and any notes.', enter='fade'),
    S('17-11-01-additional-client-details.png', 1054, [3, 90.3, 94, 5.4], 'Save client.',
      'Tap Save client. They are now in your client list, ready to choose as a buyer.', tap=[50, 93], tap_delay=0.6),
])


# ---- Essentials: invoice, market price, exchange listing ----
def T(name):
    return [l for l in open(f'{name}_narration.txt').read().split('\n\n') if l.strip()]

N = T('invoice')
invoice = spec('invoice', 'Create a watch invoice', 'INVOICE', "Check a watch's market price", '28-Invoices', [
    S('28-01-01-invoices.png', 0, [5, 17.7, 90, 8], 'Outstanding, overdue and drafts.', N[0].strip(), tap=[89.5, 84.5], tap_delay=10.9),
    S('28-04-01-new-invoice-client.png', 0, [5.5, 21.5, 88.5, 8], 'Choose the client.', N[1].strip(), enter='sheet', tap=[50, 24.8], tap_delay=0.9),
    S('28-05-01-select-existing-client.png', 0, [4, 12, 91.5, 20.2], 'Search or add a client.', N[2].strip(), enter='fade', tap=[50, 28.5], tap_delay=1.6),
    S('28-06-01-create-invoice-type.png', 0, [5, 25.2, 89, 35.5], 'A watch, an item or a service.', N[3].strip(), enter='fade', tap=[50, 30.5], tap_delay=2.6),
    S('28-07-01-create-invoice-items.png', 0, [5, 19.8, 89, 38.5], 'Description, quantity and price.', N[4].strip(), enter='fade'),
    S('28-08-01-create-invoice-pricing.png', 0, [4, 19.6, 92, 35.8], 'Currency and discount.', N[5].strip(), enter='fade'),
    S('28-09-01-create-invoice-dates.png', 0, [4, 19.6, 92, 39.7], 'Dates, notes and terms.', N[6].strip(), enter='fade'),
    S('28-10-01-create-invoice-review.png', 0, [4, 19.6, 92, 60.7], 'Review, then Create invoice.', N[7].strip(), enter='fade', tap=[50, 93], tap_delay=2.0),
    S('28-11-01-invoice-created.png', 0, [4, 80, 92, 17], 'Invoice created.', N[8].strip(), enter='fade'),
])

N = T('market_price')
MK = dict(fixed_top=25.6, bar=[PILL])
market = spec('market_price', "Check a watch's market price", 'PRICE', 'List a watch on the Exchange', '14-Market', [
    S('14-01-01-price-intel-and-pinned-watches.png', 0, [3, 32, 94, 39], 'Your pinned watches.', N[0].strip()),
    S('14-02-01-search-a-reference.png', 0, [2.5, 10.6, 71.5, 4.8], 'Search any watch.', N[1].strip(), enter='fade'),
    S('14-02-02-search-a-reference.png', 96, [3, 62, 94, 21], 'Tap a result to open it.', N[2].strip(), tap=[50, 72], tap_delay=2.8, **MK),
    S('14-13-01-watch-price-and-specifications.png', 0, [4, 38.4, 91, 17.5], 'The trade price.', N[3].strip(), enter='sheet'),
    S('14-13-01-watch-price-and-specifications.png', 0, [4, 56.4, 91, 35.6], 'Notes for your team.', N[4].strip()),
    S('14-13-03-watch-price-and-specifications.png', 906, [4, 12.5, 91, 83], 'Price history and specifications.', N[5].strip(), enter='fade'),
    S('14-13-01-watch-price-and-specifications.png', 0, [24.5, 7.4, 7.5, 3.4], 'Tap the bell.', N[6].strip(), enter='fade', tap=[28.2, 9.1], tap_delay=2.0),
    S('14-14-01-price-alert-enabled.png', 0, [13.5, 7.2, 19.5, 3.8], 'Alert on.', N[7].strip(), enter='fade'),
])

N = T('exchange_listing')
EXW = dict(fixed_top=11.9, bar=[FOOT])
listing = spec('exchange_listing', 'List a watch on the Exchange', 'EXCHANGE', 'Prepare and send a watch offer', '25-Exchange-listings', [
    S('../23-Exchange/23-01-01-discover-listings.png', 0, [84.5, 10.8, 11, 5], 'Tap + to create a listing.', N[0].strip(), tap=[90.2, 13.4], tap_delay=4.3),
    S('25-01-01-choose-listing-source.png', 0, [5, 20.8, 90, 19.8], 'Choose from inventory.', N[1].strip(), enter='sheet', tap=[50, 35.9], tap_delay=2.4),
    S('25-02-01-choose-from-inventory.png', 0, [5, 23.8, 89, 14.8], 'Pick the watch.', N[2].strip(), enter='fade', tap=[50, 31], tap_delay=2.0),
    S('25-03-01-stock-listing.png', 0, [5.5, 48.9, 89, 13.7], 'Your asking price.', N[3].strip(), enter='fade'),
    S('25-03-02-stock-listing.png', 127, [8, 48, 84, 29.5], 'Location, description, offers.', N[4].strip(), **EXW),
    S('25-04-01-review-stock-listing.png', 0, [4, 18.2, 91, 31.5], 'Review, then Publish.', N[5].strip(), enter='fade', tap=[78.5, 92.8], tap_delay=9.2),
])


# ---- Essentials: watch offer, team invite (last) ----
N = T('offer')
offer = spec('offer', 'Prepare and send a watch offer', 'OFFER', 'Invite a team member', '06-Watch', [
    S('06-01-01-watch-overview.png', 0, [48.5, 89.5, 13.5, 5.5], 'Tap Send.', N[0].strip(), tap=[55.4, 92], tap_delay=4.6),
    S('06-14-01-watch-menu-send.png', 0, [4.5, 77.3, 91, 7.4], 'Choose Email offer.', N[1].strip(), enter='fade', tap=[50, 81], tap_delay=0.8),
    S('06-22-01-send-watch-offer.png', 0, [5, 22.5, 89, 12.9], 'Choose the client.', N[2].strip(), enter='fade'),
    S('06-23-01-prepare-watch-offer.png', 0, [5, 29.3, 89, 42.5], 'Price, subject and message.', N[3].strip(), enter='fade', tap=[50, 93], tap_delay=6.6),
    S('06-24-01-review-watch-offer.png', 0, [5, 19.8, 89, 30], 'Review, then Send offer.', N[4].strip(), enter='fade', tap=[50, 93], tap_delay=4.1),
    S('06-25-01-offer-sent.png', 0, [4.5, 13.6, 60, 4.4], 'Offer sent.', N[5].strip(), enter='fade'),
], cuts=[6.33, 15.15, 23.03, 31.11, 39.34])

N = T('team_invite')
team = spec('team_invite', 'Invite a team member', 'TEAM', "That's the essentials", '36-Organisation', [
    S('../16-Workspace/16-01-04-workspace-and-settings.png', 1508, [5, 10.2, 89, 6.6], 'Open Team.', N[0].strip(), tap=[50, 13.5], tap_delay=5.0),
    S('36-02-01-team-members.png', 0, [3.5, 14.5, 93, 26.8], 'Your team.', N[1].strip(), enter='fade', tap=[94, 8.9], tap_delay=5.6),
    S('36-03-01-invite-a-team-member.png', 0, [5, 13.8, 89, 15.7], 'Email and role.', N[2].strip(), enter='sheet'),
    S('36-03-01-invite-a-team-member.png', 0, [5, 30, 90.5, 4.9], 'Admin or team member.', N[3].strip(), tap=[72.5, 93], tap_delay=7.4),
    S('36-04-01-team-member.png', 0, [3, 20.8, 93.5, 14], 'Change a role later.', N[4].strip(), enter='fade'),
    S('36-05-01-select-role.png', 0, [3.5, 79, 93, 9.6], 'Team member or Admin.', N[5].strip(), enter='fade'),
], next_label='SERIES COMPLETE')
