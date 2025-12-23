#!/usr/bin/env python3
"""
Script to identify LinkedIn URLs with formatting issues.
"""

import re
from urllib.parse import urlparse, unquote

# All LinkedIn URLs to check
urls = """https://uk.linkedin.com/in/andyhitchings
https://www.linkedin.com/in/ginmatharu
https://www.linkedin.com/in/adamfranklin1
https://www.linkedin.com/in/austinduck
https://www.linkedin.com/in/alpmimar
https://uk.linkedin.com/in/leeclarkcloud1
https://www.linkedin.com/in/inesgarciaagile/
https://nl.linkedin.com/in/martijn-schwärzer-2bb7651
https://www.linkedin.com/in/authordanobrien
https://www.linkedin.com/in/nadinalisbon/
https://nz.linkedin.com/in/nathanbmasters
https://uk.linkedin.com/in/iainclements
https://uk.linkedin.com/in/lee-roberts-396b3411
http://www.linkedin.com/in/meetsumit
https://www.linkedin.com/in/bunty/
https://www.linkedin.com/in/christopherahopper/
https://www.linkedin.com/in/yelena-slobard-00a00013/
https://www.linkedin.com/in/jesspyne/
https://www.linkedin.com/in/kevin-hoyle/
https://www.linkedin.com/in/gowonsnyder/
https://www.linkedin.com/in/mgrandel/
https://www.linkedin.com/in/amandabn1/
https://www.linkedin.com/in/inspirethainguyen/
https://www.linkedin.com/in/mariabenaventserra/
https://www.linkedin.com/in/davidmasri/
https://sk.linkedin.com/in/piatrova
https://www.linkedin.com/in/rikkehovgaard/
https://www.linkedin.com/in/maulikshahbiztech/
https://www.linkedin.com/in/sivadevaki/
https://www.linkedin.com/in/kristinaalexandra/
https://www.linkedin.com/in/pierce-mitchell-099097138/
https://www.linkedin.com/in/diogoppedro/
https://www.linkedin.com/in/yvettemontague/
https://www.linkedin.com/in/tonyzorc/
https://www.linkedin.com/in/ianmoyse/
https://www.linkedin.com/in/hyermish/
https://www.linkedin.com/in/nicholas-fiorendi-a8758820/
https://www.linkedin.com/in/matthew-dew-2159b5105/
https://www.linkedin.com/in/devinjefferies/
https://www.linkedin.com/in/ajaydubedi
https://www.linkedin.com/in/sayermartin/
https://www.linkedin.com/in/callum-gardiner-pm/
https://www.linkedin.com/in/johanyu/
https://linkedin.com/in/luciyer
https://www.linkedin.com/in/jennifercontino/
https://www.linkedin.com/in/gideonthomas/
https://www.linkedin.com/in/ralphdemol/
http://www.linkedin.com/in/aidanflynn
https://www.linkedin.com/in/simon-fowler-a098606/
https://www.linkedin.com/in/shrutisridharan/
https://www.linkedin.com/in/verolina-kintop-57310a5a/
https://www.linkedin.com/in/gailmccall
https://www.linkedin.com/in/michielvangaalen/
https://www.linkedin.com/in/tom-boyce-344a3529/
https://www.linkedin.com/in/mirashahwebdevseo/
https://www.linkedin.com/in/andytheimer/
https://www.linkedin.com/in/danny-cohen-a44a991/
https://www.linkedin.com/in/paula-gardner-executive-coach/
https://www.linkedin.com/in/dustinverbeek/
https://www.linkedin.com/in/jimdufresne/
https://www.linkedin.com/in/adamjweinger
https://www.linkedin.com/in/seyitbek/
https://www.linkedin.com/in/keelinmcdonell/
https://www.linkedin.com/in/chad-meyer-aa7222176/
https://www.linkedin.com/in/eric-ezra-rayburn-12a738/
https://www.linkedin.com/in/rinatan1/
https://www.linkedin.com/in/julia-nimchynska/
https://www.linkedin.com/in/john-green-77526555/
https://www.linkedin.com/in/kayla-s-montgomery/
https://www.linkedin.com/in/rmws/
https://www.linkedin.com/in/adamgoulston/
https://www.linkedin.com/in/sarahepting/
https://www.linkedin.com/in/darreln/
https://www.linkedin.com/in/zoe-morris/
https://www.linkedin.com/in/audreyweber/
https://www.linkedin.com/in/mohamed-bentriou/
https://www.linkedin.com/in/anacolak/
https://www.linkedin.com/in/andreatarrell/
https://www.linkedin.com/in/boyd-butler-b6382632/
https://www.linkedin.com/in/rachel-garton/
https://fi.linkedin.com/in/xixiaofinland
https://www.linkedin.com/in/hillarywalters/
https://www.linkedin.com/in/thisbrianshea/
https://www.linkedin.com/in/jfoxuk/
https://www.linkedin.com/in/stonygrunow/
https://www.linkedin.com/in/dafinot
https://www.linkedin.com/in/jaimonga/
https://www.linkedin.com/in/anngbaum/
https://www.linkedin.com/in/melaniefellay/
https://www.linkedin.com/in/libby-lienhoop-9b686442/
http://linkedin.com/in/gemmablezard
https://www.linkedin.com/in/dmitriy-ogol/
https://www.linkedin.com/in/ivanharris/
https://www.linkedin.com/in/janssensjurgen/
https://www.linkedin.com/in/aman-batra-8825476b/
https://www.linkedin.com/in/hankholiday
https://www.linkedin.com/in/helengarcia-agile/
https://www.linkedin.com/in/marianamazzeo/
https://www.linkedin.com/in/sibozzoli/
https://www.linkedin.com/in/danielenglebretson/
https://www.linkedin.com/in/amanellis/
https://www.linkedin.com/in/bradley-rice-8940b242/
https://www.linkedin.com/in/sophie-daniline-b6ab0375/
https://www.linkedin.com/in/rebekahking/
https://www.linkedin.com/in/kristihightower/
https://www.linkedin.com/in/claiborne/
https://www.linkedin.com/in/luke-potter-356379a0/
https://www.linkedin.com/in/jeff-nesler/
https://www.linkedin.com/in/naveen-vm-baa97761/
https://www.linkedin.com/in/brianlkirby/
https://www.linkedin.com/in/loritrzcinski/
https://www.linkedin.com/in/trianamurtagh/
https://www.linkedin.com/in/jordyn-jaffer-719047107/
https://www.linkedin.com/in/guyhanson/
https://www.linkedin.com/in/jamesrsullivan/
https://www.linkedin.com/in/timkoroteev/
https://www.linkedin.com/in/amnonk/
https://www.linkedin.com/in/lydiafine/
https://www.linkedin.com/in/mspatil/
https://www.linkedin.com/in/morganwiedmann/
https://www.linkedin.com/in/daljitbamford/
https://www.linkedin.com/in/annetomlin/
https://www.linkedin.com/in/laurendrugan/
https://www.linkedin.com/in/cejhoney/
https://www.linkedin.com/in/emericvictor/
https://www.linkedin.com/in/lorenzofrattini/
https://www.linkedin.com/in/kmcelrath/
https://www.linkedin.com/in/hasectic/
https://www.linkedin.com/in/sravanthi-aitha-5b026a73/
https://www.linkedin.com/in/thijs-vermeulen-1b544b9/
https://www.linkedin.com/in/mattlincoln/
https://www.linkedin.com/in/gaspar-rodriguez/
https://www.linkedin.com/in/sunshine-sunny-harmon-318988/
https://www.linkedin.com/in/adamparker99/
https://www.linkedin.com/in/ankit-taneja-68229128/
https://www.linkedin.com/in/jaimelop/
https://www.linkedin.com/in/adammico/
https://www.linkedin.com/in/billfetter/
https://www.linkedin.com/in/matthfoster/
https://www.linkedin.com/in/johann-furmann/
https://www.linkedin.com/in/dkreitter/
https://au.linkedin.com/in/mark-tossell-051489101
https://www.linkedin.com/in/neelprabhu/
https://www.linkedin.com/in/jacob-fabbri-329b59/
https://www.linkedin.com/in/jo-young-755591/
https://www.linkedin.com/in/vladshvets/
https://www.linkedin.com/in/hollygage/
https://www.linkedin.com/in/jeff-mitchell-12b24666
https://www.linkedin.com/in/asagarwal/
https://www.linkedin.com/in/imranrahman0/
https://www.linkedin.com/in/gourab-mukherjee-902a16ba/
https://www.linkedin.com/in/jeanshin/
https://in.linkedin.com/in/imravibharti
https://www.linkedin.com/in/alexander-crisp-503b61149/
https://www.linkedin.com/in/viola-eva/
https://www.linkedin.com/in/jrhuerga/
https://www.linkedin.com/in/gianluigimorselli/
https://www.linkedin.com/in/janetelliott/
https://www.linkedin.com/in/nabila1/
https://www.linkedin.com/in/erik-eaton/
https://www.linkedin.com/in/quandarycgkevin/
https://www.linkedin.com/in/paul-staz/?originalSubdomain=ca
https://www.linkedin.com/in/theresa-duecker/?locale=de_DE
https://www.linkedin.com/in/tobindonal/
https://www.linkedin.com/in/vernonkeenan/
https://www.linkedin.com/in/pasha-s-5901161a1
https://www.linkedin.com/in/szandor/?originalSubdomain=de
https://www.linkedin.com/in/nanagregg/
https://www.linkedin.com/in/chris-rothstein-4047012/
https://www.linkedin.com/in/marcus-udokang/
https://www.linkedin.com/in/shum7n/
https://www.linkedin.com/in/fabientaillon/
https://www.linkedin.com/in/sabuhiy/
https://www.linkedin.com/in/jscottbritton/
https://www.linkedin.com/in/migena-marina/
https://www.linkedin.com/in/bryce-m-jones/
https://www.linkedin.com/in/toddhalfpenny/
https://www.linkedin.com/in/carlmortimer/
https://www.linkedin.com/in/mike-w-38918429/
https://www.linkedin.com/in/lisaaburton/
https://www.linkedin.com/in/yumiibrahimzade/
https://www.linkedin.com/in/joshuamatthews/
https://www.linkedin.com/in/valentina-maroz-3238b61b8/
https://www.linkedin.com/in/natalieannredman/
https://www.linkedin.com/in/john-green-77526555/
https://www.linkedin.com/in/jennamolby/?originalSubdomain=ca
https://www.linkedin.com/in/sophiafrancis/
https://www.linkedin.com/in/robin-dijst-80491b82/
https://www.linkedin.com/in/richardbcunningham/
https://www.linkedin.com/in/brandychi/
https://www.linkedin.com/in/krishna-manchikanti/
https://www.linkedin.com/in/sueellenpayments/
https://www.linkedin.com/in/denis-gurbuz-195251193/
https://www.linkedin.com/in/annamccowan/
https://www.linkedin.com/in/davidgiller/
https://www.linkedin.com/in/jordancpearson/
https://www.linkedin.com/in/branden-bellanca/
https://www.linkedin.com/in/alex-choi-85909712b/
https://www.linkedin.com/in/kimberlyhbarnes/
https://www.linkedin.com/in/vokrinkova/
https://www.linkedin.com/in/joanne-cheevers-61354a8/
https://www.linkedin.com/in/ausrapuniskyte/
https://www.linkedin.com/in/ikewagh/
https://www.linkedin.com/in/epavlov/
https://www.linkedin.com/in/anna-lysiuk/
https://www.linkedin.com/in/adinaghetiu/
https://www.linkedin.com/in/nataliia-romanchuk-873652b0/
https://www.linkedin.com/in/patrickjrbryden/
https://www.linkedin.com/in/jtihonov/?originalSubdomain=lv
https://www.linkedin.com/in/danielabarber/
https://www.linkedin.com/in/patosapir/
https://www.linkedin.com/in/andreaonhaus/
https://www.linkedin.com/in/jonjessup/overlay/photo/
https://www.linkedin.com/in/ravi-t-a20863132/
https://www.linkedin.com/in/eliot/
https://www.linkedin.com/in/micahcrittenden/
https://www.linkedin.com/in/tdrnk/
https://www.linkedin.com/in/matt-hammel-84a38054/
https://www.linkedin.com/in/aaronbeashel/
https://www.linkedin.com/in/himanshu-nehra-4b9b74206/?originalSubdomain=in
https://www.linkedin.com/in/shanesmyth8/
https://www.linkedin.com/in/victor-blasco/?ppe=1
https://www.linkedin.com/in/marcreiduk/
https://www.linkedin.com/in/kyallmai/
https://www.linkedin.com/in/luke-carlino-628b2714b/
https://www.linkedin.com/in/singhbhavana8/
https://www.linkedin.com/in/thomas-theunen-10905680/
https://www.linkedin.com/in/julianlankstead/
https://www.linkedin.com/in/ryan-kuhlman-7021a212/
https://www.linkedin.com/in/dkoshedzhiyska/
https://www.linkedin.com/in/divs-chauhan-salesforce-solutions-architect/
https://www.linkedin.com/in/geosley/
https://www.linkedin.com/in/nia-o-830245112/
https://www.linkedin.com/in/jjjessup/
https://www.linkedin.com/in/jakubdabkowski/
https://www.linkedin.com/in/ashvinbhatt/
https://www.linkedin.com/in/nazar-mykytyn-b180503b/
https://www.linkedin.com/in/nblsn/
https://www.linkedin.com/in/ellie-copp-69043225/
https://www.linkedin.com/in/charlottechristopherson/
https://www.linkedin.com/in/luke-freeland-676a8431/
https://www.linkedin.com/in/gayathri-shivakumar-9b600822/
https://www.linkedin.com/in/slyvia-dougherty/
https://www.linkedin.com/in/eduard-panin-840696108/
https://www.linkedin.com/in/jd-fuller/
https://www.linkedin.com/in/jakub-stefaniak-cta/
https://www.linkedin.com/in/itisALLAN/
https://www.linkedin.com/in/mscmobile/
https://www.linkedin.com/in/saniul-ali/
https://www.linkedin.com/in/ryangoodmansd/
https://www.linkedin.com/in/darrenmass/
https://www.linkedin.com/in/gammydodger
https://www.linkedin.com/in/ronnybel/
https://www.linkedin.com/in/utkarshanand96/
https://www.linkedin.com/in/sebastien-tang-salesforce/
https://www.linkedin.com/in/dannyteng/
https://www.linkedin.com/in/mhlines/
https://www.linkedin.com/in/samantha-hops-233a3a172/
https://www.linkedin.com/in/laura-bowmer/
https://www.linkedin.com/in/josearroyopacas/
https://www.linkedin.com/in/borismustapic/
https://www.linkedin.com/in/ananyaagrawalsalesforce/
https://www.linkedin.com/in/marcachkar/
https://www.linkedin.com/in/saisocial/
https://www.linkedin.com/in/davidmnelson/
https://www.linkedin.com/in/crayne/
https://www.linkedin.com/in/igor-kudryk/
https://www.linkedin.com/in/joegaska/
https://www.linkedin.com/in/klaudiusz-koronkiewicz-a96348275/
https://www.linkedin.com/in/kiefer-szurszewski-534246254/
https://www.linkedin.com/in/roman-davydov-105850137/
https://www.linkedin.com/in/thomasprouvot/
https://www.linkedin.com/in/runadkat/
https://www.linkedin.com/in/jamie-stinson-douglas-2a35a313a/
https://www.linkedin.com/in/laurennkennedy/
https://www.linkedin.com/in/idrees-shafiq/
https://www.linkedin.com/in/charlottehumberston/
https://www.linkedin.com/in/ryan-wong-b671a515/
https://www.linkedin.com/in/artwest/
https://www.linkedin.com/in/eamon-ronan-716246204/
https://www.linkedin.com/in/diana-stenson/
https://www.linkedin.com/in/tammybegley/
https://www.linkedin.com/in/nikosmitrakis/
https://www.linkedin.com/in/andycampbellcertinia/
https://www.linkedin.com/in/dustinbui/
https://www.linkedin.com/in/austintam/
https://www.linkedin.com/in/agarwalpallavi/
https://www.linkedin.com/in/hayleycoxon/
https://www.linkedin.com/in/swcrane/
https://www.linkedin.com/in/sfdx/
https://www.linkedin.com/in/patrick-cronan-6425a8a/
https://www.linkedin.com/in/arnaud-treps-b505541/
https://www.linkedin.com/in/susannahkate/
https://www.linkedin.com/in/mikesamboy/
https://www.linkedin.com/in/mcmason/
https://www.linkedin.com/in/angel-suon/
https://www.linkedin.com/in/cassia-wallach/
https://www.linkedin.com/in/esko-hannula-78b457/
https://www.linkedin.com/in/gloriarama/
https://www.linkedin.com/in/james-leblanc-bb221530/
https://www.linkedin.com/in/sonarbrad/
https://www.linkedin.com/in/mit-blanchard/
https://www.linkedin.com/in/sarahbellpr/
https://www.linkedin.com/in/alextsherwood/
https://www.linkedin.com/in/samuelarroyo/
https://www.linkedin.com/in/david-runciman-2216aa181/
https://www.linkedin.com/in/eliza-pepper-b6620023a/
https://www.linkedin.com/in/lizziepriestley/
https://www.linkedin.com/in/ellis-toms/
https://www.linkedin.com/in/holly-fae-bracewell/
https://www.linkedin.com/in/holly-white-b717a942/
https://www.linkedin.com/in/craigprobus/
https://www.linkedin.com/in/jsalem/
https://www.linkedin.com/in/leeaber/
https://www.linkedin.com/in/matthew-hutchison-product-marketing/
https://www.linkedin.com/in/mike-melone/
https://www.linkedin.com/in/slavabilan/
https://www.linkedin.com/in/jeffostenson/
https://www.linkedin.com/in/joecasson
http://linkedin.com/in/maura-rivera-43b13414
https://www.linkedin.com/in/alyssa-abbey-a497403/
https://www.linkedin.com/in/dsanchez21b/
https://www.linkedin.com/in/josephrishe/
https://www.linkedin.com/in/gijshovens/
https://www.linkedin.com/in/muj-choudhury-20b4a8/
https://www.linkedin.com/in/gokulsuresh/
https://www.linkedin.com/in/priyanka-malik-6725b353/
https://www.linkedin.com/in/alina-makarova-77b1a9b2/
https://www.linkedin.com/in/anthony-lamot/
https://www.linkedin.com/in/joe-morris-writer/
https://www.linkedin.com/in/salesforcetay/
https://www.linkedin.com/in/anupjadhav/
https://www.linkedin.com/in/michaela-mcgill/
https://www.linkedin.com/in/romainblanc/
https://www.linkedin.com/in/michaelfergusonsalesforce/
https://www.linkedin.com/in/morepalmer/
https://www.linkedin.com/in/sydniemulcahy/
https://www.linkedin.com/in/danielstange/
https://www.linkedin.com/in/veroljub/
https://www.linkedin.com/in/igorstuyver/
https://www.linkedin.com/in/richardfelle/
https://www.linkedin.com/in/mark-reid-waeg/
https://www.linkedin.com/in/amy-johnston-054426180/
https://www.linkedin.com/in/billkuehler/
https://www.linkedin.com/in/lissa0977/
https://www.linkedin.com/in/rynicolemiller/
https://www.linkedin.com/in/joy-o-a0a020102/
https://www.linkedin.com/in/paulaamerico/
https://www.linkedin.com/in/dankingsley/
https://www.linkedin.com/in/galsiloni/
https://www.linkedin.com/in/aylin-a-b8a616158/
https://www.linkedin.com/in/bashdin/
https://www.linkedin.com/in/robdsmith/
https://www.linkedin.com/in/simionpetrov/
https://www.linkedin.com/in/annalisa-duina-688199139/
https://www.linkedin.com/in/chantell-warren-1b4983133/
https://www.linkedin.com/in/ericdreshfield/
https://www.linkedin.com/in/philweinmeister/
https://www.linkedin.com/in/jarrodkingston/
https://www.linkedin.com/in/maxrudman/
https://www.linkedin.com/in/elisa-mustonen-9916b3107/
https://www.linkedin.com/in/taylorelizabethlint/
https://www.linkedin.com/in/garrypolmateer/
https://www.linkedin.com/in/petr-mudroch/
https://www.linkedin.com/in/alec-dorner/
https://www.linkedin.com/in/jenniferfiocca/
https://www.linkedin.com/in/christinammcloughlin/
https://www.linkedin.com/in/alena-k-19619820b/
https://www.linkedin.com/in/jonathanshea/
https://www.linkedin.com/in/mezyk/
https://www.linkedin.com/in/yucemoran/
https://www.linkedin.com/in/eunice-wong-ze-way-685b1a169/
https://www.linkedin.com/in/jamielowe1990/
https://www.linkedin.com/in/nick-yokanovich/
https://www.linkedin.com/in/conorebbs/
https://www.linkedin.com/in/frankjferris/
https://www.linkedin.com/in/larsmalmqvist/
https://www.linkedin.com/in/pragatisinha/
https://www.linkedin.com/in/manishthaduri/
https://www.linkedin.com/in/ori-fishman/
https://www.linkedin.com/in/safiyyahgareeboo/
https://www.linkedin.com/in/dale-brown-040613242/
https://www.linkedin.com/in/stefan-mohapp/
https://www.linkedin.com/in/dineshyadav02/
https://www.linkedin.com/in/david-chater-4b0b68101/
https://www.linkedin.com/in/andrewdavis-io/
https://www.linkedin.com/in/jereriahmanning/
https://www.linkedin.com/in/andrevankampen/
https://www.linkedin.com/in/claire-james-a91b32229/
https://www.linkedin.com/in/yvessinkgraven/
https://www.linkedin.com/in/sarah-kelleher/
https://www.linkedin.com/in/dee-surico/
https://www.linkedin.com/in/amit-midha/
https://www.linkedin.com/in/burjanova/
https://www.linkedin.com/in/shyamo/
https://www.linkedin.com/in/mattgvazdinskas/
https://www.linkedin.com/in/watthamlett/
https://www.linkedin.com/in/valerioneri
https://www.linkedin.com/in/megantuano/
https://www.linkedin.com/in/abuffa/
https://www.linkedin.com/in/c%C3%A9dric-verg%C3%A9-48334111/
https://www.linkedin.com/in/anna-babur-378190169/
https://www.linkedin.com/in/ananddosapati/
https://www.linkedin.com/in/anderson-christina/
https://www.linkedin.com/in/pennytownsendsfdc/
https://www.linkedin.com/in/sarahernandezmu%C3%B1oz/
https://www.linkedin.com/in/alexandre-ruiz/
https://www.linkedin.com/in/bruno-pereira-elven/
https://www.linkedin.com/in/alex-walter-02a580237/
https://www.linkedin.com/in/rakishgobi/
https://www.linkedin.com/in/brandon-z-wang-212263146/
https://www.linkedin.com/in/ryan-hitchler/
https://www.linkedin.com/in/pankajnamdeo/
https://www.linkedin.com/in/chris-mascaro/
https://www.linkedin.com/in/david-brooks-1a334b/
https://www.linkedin.com/in/stacy-oleary/
https://www.linkedin.com/in/adamerstelle/
https://www.linkedin.com/in/sforcerocker/
https://www.linkedin.com/in/talfrumerman/
https://www.linkedin.com/in/olsonjenn05/
https://www.linkedin.com/in/matej-%C4%91ani%C4%87-2698771ab/
https://www.linkedin.com/in/mike-bogan/
https://www.linkedin.com/in/flopitaux/
https://www.linkedin.com/in/viral-patel-b6804b1/
https://www.linkedin.com/in/valentin-keuleyan/overlay/photo/
https://www.linkedin.com/in/natasha-ellis-knight/
https://www.linkedin.com/in/billhagarty
https://www.linkedin.com/in/bart-lont-22a3573/
https://www.linkedin.com/in/lee-van-cromvoirt-73900612/
https://www.linkedin.com/in/tantathow/
https://www.linkedin.com/in/erikeklund414/
https://www.linkedin.com/in/kim-peterson-63042919/
https://www.linkedin.com/in/rob-rooke-ab570979/overlay/photo/
https://www.linkedin.com/in/olesia-melnichenko/
https://www.linkedin.com/in/jeff-sample/
https://www.linkedin.com/in/iangotts/
https://www.linkedin.com/in/julia-solis/
https://www.linkedin.com/in/anastasia-posivets-018b16167/
https://www.linkedin.com/in/jasonkilp/
https://www.linkedin.com/in/annekagupta/
https://www.linkedin.com/in/samuel-panal/?originalSubdomain=be
https://www.linkedin.com/in/siddharth-garg-b63798116/
https://www.linkedin.com/in/nicola-di-santantonio/
https://www.linkedin.com/in/dmitrikhanine/
https://www.linkedin.com/in/ann-marie-khor/
https://www.linkedin.com/in/phrichard/
https://www.linkedin.com/in/salomaa/
https://www.linkedin.com/in/brandon-mcquade-79768991/
https://www.linkedin.com/in/tomas-queiros/
https://www.linkedin.com/in/jacobguertin/
https://www.linkedin.com/in/adrian-barrera/
https://www.linkedin.com/in/andrew-cook-9832282a/
https://www.linkedin.com/in/pfendt/
https://www.linkedin.com/in/nathan-coppinger-310171116/
https://www.linkedin.com/in/rpokhriyal/
https://www.linkedin.com/in/zachary-nonnemacher/
https://www.linkedin.com/in/alan-bebchik/
https://www.linkedin.com/in/daryl-moon/
https://www.linkedin.com/in/sai-vardhan-755b55304/
https://www.linkedin.com/in/julie-russell-89a5983/
https://www.linkedin.com/in/ajmcolburn/
https://www.linkedin.com/in/jeremysteinbring/
https://www.linkedin.com/in/nick-bryner/
https://www.linkedin.com/in/tarawalton/
https://www.linkedin.com/in/belkin/
https://www.linkedin.com/in/zaynadar/
https://www.linkedin.com/in/timokovala/
https://www.linkedin.com/in/bethvickers/
https://www.linkedin.com/in/pranu-sebastian-amdrodd/
https://www.linkedin.com/in/javier-ramirez-salesforce-inforge/
https://www.linkedin.com/in/viktoriya-mishchuk-b0a902166/
https://www.linkedin.com/in/kateahare/
https://www.linkedin.com/in/leahclark1/
https://www.linkedin.com/in/olexandra-tryzna-b869a31a6/
https://www.linkedin.com/in/james-melville-2913a530/
https://www.linkedin.com/in/samgtaylor/
https://www.linkedin.com/in/deepak-malkani-725649209/?utm_source=share&utm_campaign=share_via&utm_content=profile&utm_medium=android_app
https://www.linkedin.com/in/chris-atwood-82198b1/
https://www.linkedin.com/in/nina-matusevich/
https://www.linkedin.com/in/julie-marques-b2982816/
https://www.linkedin.com/in/sureka-a-r-k/
https://www.linkedin.com/in/joncline/
https://www.linkedin.com/in/martin-davis-mj-0428b6160/
https://www.linkedin.com/in/bridget-abercrombie-05238a23/
https://www.linkedin.com/in/alyssamlefebvre/
https://www.linkedin.com/in/ellidubanoski/
https://www.linkedin.com/in/bradleywcondon/
https://www.linkedin.com/in/jumber/
https://www.linkedin.com/in/windmillsoftjakekee/
https://www.linkedin.com/in/mykhailo-radchenko
https://www.linkedin.com/in/chrisfederspiel/
https://www.linkedin.com/in/rob-cowell/
https://www.linkedin.com/in/danny-gelfenbaum/
https://www.linkedin.com/in/walidsarkis3/
https://www.linkedin.com/in/bulentdogan/
https://www.linkedin.com/in/mariamyre/
https://www.linkedin.com/in/satha-annamalai/
https://www.linkedin.com/in/philipschweizer/
https://www.linkedin.com/in/se6wagner/
https://www.linkedin.com/in/hannahlfreeman/
https://www.linkedin.com/in/ziahasheem/
https://www.linkedin.com/in/gautam-wadhwa-5b7b711a8/
https://www.linkedin.com/in/caitlin-graaf-bb021462/
https://www.linkedin.com/in/richardgregorio/
https://www.linkedin.com/in/doriansabitov/
https://www.linkedin.com/in/hamzaabib/
https://www.linkedin.com/in/lucabelligoli
https://www.linkedin.com/in/lilliebeiting/
https://www.linkedin.com/in/danielrolli/
https://www.linkedin.com/in/eoghan-mcmullen-196b92113
https://www.linkedin.com/in/nancyroller/
https://www.linkedin.com/in/abducre8?utm_source=share&utm_campaign=share_via&utm_content=profile&utm_medium=ios_app
https://www.linkedin.com/in/zrothstein/
https://www.linkedin.com/in/fernanda-barbosu/
https://www.linkedin.com/in/ruben-van-de-kamp/
https://www.linkedin.com/in/jack-mccurdy/
https://www.linkedin.com/in/alejandrasivori/
https://www.linkedin.com/in/andrewnerney/
https://www.linkedin.com/in/parameswarareddypalle/
https://www.linkedin.com/in/stacie-poon/
https://www.linkedin.com/in/realvanessagrant/
https://www.linkedin.com/in/tiffanydkesq/
https://www.linkedin.com/in/matthewrcouillard/
https://www.linkedin.com/in/guy-tawney-a7209a1b/
https://www.linkedin.com/in/ran-michael-msc-pmp/
https://www.linkedin.com/in/mat-roche-3b194014/
https://www.linkedin.com/in/nancy-al-kalach/
https://www.linkedin.com/in/vivekviswanathan/
https://www.linkedin.com/in/reid-scoggins-871228122/
https://www.linkedin.com/in/ryavan02/
https://www.linkedin.com/in/liha-a-2b09a0267/
https://www.linkedin.com/in/lucabenini/
https://www.linkedin.com/in/jackmcglinchey/
https://www.linkedin.com/in/margauxduff/
https://www.linkedin.com/in/david-picksley/
https://www.linkedin.com/in/preeti-ladwa
https://www.linkedin.com/in/nadiyakreynin/
https://www.linkedin.com/in/hirenvshah/
https://www.linkedin.com/in/carljgayle/
https://www.linkedin.com/in/talfrankfurt/
https://www.linkedin.com/in/darveverka/
https://www.linkedin.com/in/jordan-nelson-salesforce/
https://www.linkedin.com/in/pablo-gonzalez-alvarez-13a4b956/
https://www.linkedin.com/in/xaverylisinski/
https://www.linkedin.com/in/christinascarmeas/
https://www.linkedin.com/in/ashleighannoconnor/
https://www.linkedin.com/in/parul-gupta-627372124/
https://www.linkedin.com/in/alessio-ilari-625038135/
https://www.linkedin.com/in/emmalouisekeeling/
https://www.linkedin.com/in/vincent-z-lee/
https://www.linkedin.com/in/paulginsberg/
https://www.linkedin.com/in/christophertayloruk/
https://www.linkedin.com/in/karen-tafa/
https://www.linkedin.com/in/erankirshenboim/
https://www.linkedin.com/in/karenwilliamsflorida/
https://www.linkedin.com/in/shsuniljith/
https://www.linkedin.com/in/sarah-casteel/
https://www.linkedin.com/in/rajumalhotra/
https://www.linkedin.com/in/glennan/
https://www.linkedin.com/in/sarat-m-138b2279/
https://www.linkedin.com/in/anakbertuzzi/
https://www.linkedin.com/in/sanjay-gorantla-165a251b2/
https://www.linkedin.com/in/vuks/
https://www.linkedin.com/in/paulbattisson/
https://www.linkedin.com/in/tim-ziter-92589bb/
https://www.linkedin.com/in/hicham-el-mansouri/
https://www.linkedin.com/in/kennyvanbeeck/
https://www.linkedin.com/in/george-ogdon-469a21108/
https://www.linkedin.com/in/muskangupta26/
https://www.linkedin.com/in/saiakshithag/
https://www.linkedin.com/in/shamli-nikam-0444s333/
https://www.linkedin.com/in/kristyna-turner/
https://www.linkedin.com/in/hanna-nimchuk/
https://www.linkedin.com/in/nsombu/
https://www.linkedin.com/in/gregbarlin/
https://www.linkedin.com/in/christinehortoneditor/
https://www.linkedin.com/in/lauralabonte1/
https://www.linkedin.com/in/ukgangula
https://www.linkedin.com/in/ruth-bolster-b3433554/
https://www.linkedin.com/in/yanick-abraham/
https://www.linkedin.com/in/vishal0soni/
https://www.linkedin.com/in/sallyboyer
https://www.linkedin.com/in/kennyvanbeeck/
https://www.linkedin.com/in/nethaji-kapavarapu
https://www.linkedin.com/in/jaiminp314/
https://www.linkedin.com/in/beechhorn/
https://www.linkedin.com/in/sivasainadella/
https://www.linkedin.com/in/timschuitemaker/
https://www.linkedin.com/in/jason-sun-1204122/
https://www.linkedin.com/in/bassemmarji/
https://www.linkedin.com/in/rsoesemann/
https://www.linkedin.com/in/waqasnazir/
https://www.linkedin.com/in/ishratbhatti/
https://www.linkedin.com/in/ed-cho/
https://www.linkedin.com/in/bhumikaudani/
https://www.linkedin.com/in/jason-clark-b95799223/
https://www.linkedin.com/in/alekhyam/
https://www.linkedin.com/in/brian-olearczyk-7199365/
https://www.linkedin.com/in/darren-poutra-67576113/
https://www.linkedin.com/in/kelsey-teske/
https://www.linkedin.com/in/shrey-tyagi-07999156/
https://www.linkedin.com/in/ash-finnegan-a8b764143
https://www.linkedin.com/in/andrea-maria-escobar-robles-
https://www.linkedin.com/in/billappleton/
https://www.linkedin.com/in/ramakrishnanvijay/
https://www.linkedin.com/in/scotteganhouse/
https://www.linkedin.com/in/aidan-harding/
https://www.linkedin.com/in/rupali-sharma28
https://www.linkedin.com/in/sai-t-22653517a/
https://www.linkedin.com/in/srinivas-sandiri-3464672b
https://www.linkedin.com/in/claudia-mcphail-843348181/
https://www.linkedin.com/in/harinarayana-swaroop-168a4522a/
https://www.linkedin.com/in/deepak-bahuleyan-66212915/
https://www.linkedin.com/in/melissahilldees/
https://www.linkedin.com/in/atlascan/
https://www.linkedin.com/in/jeremy-a-carmona/
https://www.linkedin.com/in/jsenthilvelan/"""

url_list = [u.strip() for u in urls.strip().split('\n') if u.strip()]

print(f"Total URLs to check: {len(url_list)}")
print("=" * 80)

# Issues to check for
issues = []

for url in url_list:
    url_issues = []

    # Check for /overlay/photo/ at the end (incomplete URL)
    if '/overlay/photo/' in url:
        url_issues.append("Contains '/overlay/photo/' - likely incomplete URL copied from photo view")

    # Check for URLs ending with hyphen (incomplete profile ID)
    parsed = urlparse(url)
    path = parsed.path.rstrip('/')
    if path.endswith('-'):
        url_issues.append("Profile ID ends with hyphen - appears incomplete")

    # Check for query parameters that might indicate copy/paste issues
    if 'utm_source' in url or 'utm_campaign' in url:
        url_issues.append("Contains tracking parameters (may still work but could be cleaned up)")

    # Check for http:// instead of https://
    if url.startswith('http://'):
        url_issues.append("Uses HTTP instead of HTTPS (may redirect)")

    # Check for missing www
    if url.startswith('https://linkedin.com') or url.startswith('http://linkedin.com'):
        url_issues.append("Missing 'www.' subdomain (may redirect)")

    # Check for very short profile IDs (less than 3 chars)
    profile_id_match = re.search(r'/in/([^/?]+)', url)
    if profile_id_match:
        profile_id = profile_id_match.group(1)
        if len(profile_id) < 3:
            url_issues.append(f"Very short profile ID: '{profile_id}'")

    if url_issues:
        issues.append((url, url_issues))

print("\nURLs WITH POTENTIAL ISSUES:")
print("=" * 80)

if issues:
    for url, url_issues in issues:
        print(f"\n{url}")
        for issue in url_issues:
            print(f"  - {issue}")
else:
    print("No obvious formatting issues found.")

print(f"\n\nSUMMARY:")
print(f"  Total URLs: {len(url_list)}")
print(f"  URLs with potential issues: {len(issues)}")

# Categorize the issues
overlay_photo = [u for u, i in issues if any('/overlay/photo/' in issue for issue in i)]
incomplete = [u for u, i in issues if any('incomplete' in issue.lower() for issue in i)]
http_urls = [u for u, i in issues if any('HTTP instead of HTTPS' in issue for issue in i)]
tracking_params = [u for u, i in issues if any('tracking parameters' in issue for issue in i)]
missing_www = [u for u, i in issues if any("Missing 'www.'" in issue for issue in i)]

print(f"\nISSUES BY CATEGORY:")
print(f"  Incomplete '/overlay/photo/' URLs: {len(overlay_photo)}")
print(f"  Incomplete profile IDs (ending in -): {len(incomplete)}")
print(f"  HTTP instead of HTTPS: {len(http_urls)}")
print(f"  Contains tracking parameters: {len(tracking_params)}")
print(f"  Missing www subdomain: {len(missing_www)}")

# Print the definite problem URLs
print("\n" + "=" * 80)
print("DEFINITELY MALFORMED URLs (should be fixed):")
print("=" * 80)
for url in overlay_photo + incomplete:
    print(f"  {url}")
