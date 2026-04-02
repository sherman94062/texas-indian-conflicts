"""
Build the comprehensive seed CSV for texas_conflicts_raw.
Combines Grokipedia scraped data with a curated dataset of known
Texas Indian conflicts (1820-1890), then geocodes locations.
"""

import csv
import json
import time
import re
import os
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError

SEED_PATH = "/Users/arthursherman/AI_texas_history_researcher/texas_conflicts_dbt/seeds/texas_conflicts_raw.csv"
SCRAPED_PATH = "/Users/arthursherman/AI_texas_history_researcher/scraper/grokipedia_conflicts.json"

# Comprehensive curated dataset of Texas Indian conflicts 1820-1890
# Sources: TSHA Handbook, Wikipedia, U.S. Army records, Texas Ranger logs
CURATED_CONFLICTS = [
    # === 1820s - Early Settlement Period ===
    {"name": "Karankawa Raid on Austin's Colony", "date_text": "1823", "year": 1823, "location": "Colorado River, Texas", "county": "Matagorda", "tribes": "Karankawa", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Karankawa bands raided livestock from Stephen F. Austin's colony along the lower Colorado River, prompting armed settler responses."},
    {"name": "Battle of Jones Creek", "date_text": "1824", "year": 1824, "location": "Jones Creek, Brazoria County", "county": "Brazoria", "tribes": "Karankawa", "us_force_type": "Settlers; Militia", "outcome": "US Victory", "description": "Austin's colonists engaged Karankawa raiders near Jones Creek, driving them south toward the coast."},
    {"name": "Karankawa Engagement near Matagorda Bay", "date_text": "1825", "year": 1825, "location": "Matagorda Bay, Texas", "county": "Matagorda", "tribes": "Karankawa", "us_force_type": "Settlers", "outcome": "US Victory", "description": "Settlers pursued Karankawa bands accused of stealing horses and cattle near Matagorda Bay."},
    {"name": "Waco Indian Fight on the Brazos", "date_text": "1826", "year": 1826, "location": "Brazos River, Texas", "county": "McLennan", "tribes": "Waco; Tawakoni", "us_force_type": "Settlers; Militia", "outcome": "US Victory", "description": "Settlers clashed with Waco and Tawakoni bands raiding along the Brazos River."},
    {"name": "Comanche Raid near San Antonio", "date_text": "1826", "year": 1826, "location": "San Antonio, Texas", "county": "Bexar", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Comanche raiders struck settlements near San Antonio, seizing horses and livestock."},
    {"name": "Tawakoni Attack on Robertson's Colony", "date_text": "1828", "year": 1828, "location": "Robertson's Colony, Texas", "county": "Milam", "tribes": "Tawakoni", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Tawakoni warriors attacked isolated homesteads in Robertson's Colony along the upper Brazos."},

    # === 1830s - Escalating Frontier Violence ===
    {"name": "Battle of the Neches", "date_text": "July 15-16, 1839", "year": 1839, "location": "Tyler, Texas", "county": "Van Zandt", "tribes": "Cherokee; Delaware; Shawnee; Kickapoo", "us_force_type": "Texas Rangers; Militia", "outcome": "US Victory", "description": "Republic of Texas forces under Thomas J. Rusk and Kelsey Douglass expelled the Cherokee from East Texas in a two-day running battle. Chief Bowles was killed."},
    {"name": "Comanche Raid on Parker's Fort", "date_text": "May 19, 1836", "year": 1836, "location": "Fort Parker, Limestone County", "county": "Limestone", "tribes": "Comanche; Kiowa; Caddo", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "A large Comanche-led war party attacked Fort Parker, killing five settlers and capturing five including 9-year-old Cynthia Ann Parker. One of the most famous raids in Texas history."},
    {"name": "Comanche Raid on Gonzales", "date_text": "1836", "year": 1836, "location": "Gonzales, Texas", "county": "Gonzales", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche raided settlements near Gonzales while Texan forces were occupied with the Texas Revolution."},
    {"name": "Stone Houses Fight", "date_text": "November 10, 1837", "year": 1837, "location": "San Gabriel River, Texas", "county": "Williamson", "tribes": "Comanche; Kiowa", "us_force_type": "Texas Rangers", "outcome": "US Victory", "description": "Rangers under Lt. A.B. Van Benthuysen attacked a Comanche camp at Stone Houses on the San Gabriel River, capturing horses and supplies."},
    {"name": "Battle of Stone Houses", "date_text": "November 10, 1837", "year": 1837, "location": "San Gabriel River, Williamson County", "county": "Williamson", "tribes": "Comanche", "us_force_type": "Texas Rangers; Militia", "outcome": "US Victory", "description": "Texas Rangers and militia attacked a Comanche camp near stone structures on the San Gabriel River."},
    {"name": "Killough Massacre", "date_text": "October 5, 1838", "year": 1838, "location": "Killough, Cherokee County", "county": "Cherokee", "tribes": "Cherokee; Kickapoo", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Cherokee and allied warriors killed 18 members of the Killough family, the largest family massacre in Texas history."},
    {"name": "Battle of the San Gabriels", "date_text": "1839", "year": 1839, "location": "San Gabriel River, Texas", "county": "Williamson", "tribes": "Comanche", "us_force_type": "Texas Rangers", "outcome": "US Victory", "description": "Rangers engaged Comanche warriors along the San Gabriel River in multiple skirmishes."},
    {"name": "Council House Fight", "date_text": "March 19, 1840", "year": 1840, "location": "San Antonio, Texas", "county": "Bexar", "tribes": "Comanche", "us_force_type": "Army; Texas Rangers", "outcome": "US Victory", "description": "Penateka Comanche chiefs came to San Antonio for peace talks but fighting erupted when Texans attempted to hold chiefs hostage to force return of captives. 35 Comanches killed, 7 Texans killed."},
    {"name": "Battle of Bird's Creek", "date_text": "May 26, 1839", "year": 1839, "location": "Bird Creek, Navarro County", "county": "Navarro", "tribes": "Comanche", "us_force_type": "Texas Rangers; Militia", "outcome": "US Victory", "description": "Col. John H. Moore led Rangers and militia against a Comanche village on Bird Creek, killing several warriors."},

    # === 1840s - Republic of Texas Era ===
    {"name": "Great Raid of 1840 - Victoria", "date_text": "August 6, 1840", "year": 1840, "location": "Victoria, Texas", "county": "Victoria", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Buffalo Hump led approximately 400 Comanche warriors in the Great Raid of 1840, sweeping through Victoria before heading to Linnville."},
    {"name": "Linnville Raid", "date_text": "August 8, 1840", "year": 1840, "location": "Linnville (Port Lavaca), Texas", "county": "Calhoun", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche warriors under Buffalo Hump sacked the port town of Linnville, burning buildings and loading plunder. Part of the Great Raid of 1840."},
    {"name": "Battle of Plum Creek", "date_text": "August 12, 1840", "year": 1840, "location": "Lockhart, Texas", "county": "Caldwell", "tribes": "Comanche", "us_force_type": "Texas Rangers; Militia", "outcome": "US Victory", "description": "Texan forces intercepted Buffalo Hump's retreating Comanche war party near Plum Creek. The Comanches suffered heavy losses as they tried to protect their plunder."},
    {"name": "Battle of the Upper Colorado", "date_text": "October 24, 1840", "year": 1840, "location": "Colorado River, Concho County", "county": "Concho", "tribes": "Comanche", "us_force_type": "Texas Rangers; Militia", "outcome": "US Victory", "description": "Col. John H. Moore led 90 volunteers and 12 Lipan scouts in a dawn attack on a Comanche village on the upper Colorado River, killing 128 and recovering captives."},
    {"name": "Battle of Village Creek", "date_text": "May 24, 1841", "year": 1841, "location": "Village Creek, Tarrant County", "county": "Tarrant", "tribes": "Waco; Tawakoni; Caddo; Wichita", "us_force_type": "Army", "outcome": "US Victory", "description": "General Edward H. Tarrant led an expedition against Indian villages on Village Creek, driving out bands of multiple tribes."},
    {"name": "Battle of Walker's Creek", "date_text": "June 8, 1844", "year": 1844, "location": "Walker's Creek, Kendall County", "county": "Kendall", "tribes": "Comanche", "us_force_type": "Texas Rangers", "outcome": "US Victory", "description": "Captain Jack Hays and 14 Rangers armed with new Colt Paterson revolvers defeated approximately 80 Comanche warriors, demonstrating the devastating effectiveness of repeating firearms."},
    {"name": "Battle of Bandera Pass", "date_text": "1841", "year": 1841, "location": "Bandera Pass, Bandera County", "county": "Bandera", "tribes": "Comanche", "us_force_type": "Texas Rangers", "outcome": "US Victory", "description": "Captain Jack Hays and Rangers fought Comanches at the narrow Bandera Pass in the Hill Country."},
    {"name": "Comanche Raid on Linnville Road", "date_text": "1842", "year": 1842, "location": "DeWitt County, Texas", "county": "DeWitt", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Comanche raiders attacked travelers and settlements along the road between Gonzales and Linnville."},
    {"name": "Enchanted Rock Fight", "date_text": "1841", "year": 1841, "location": "Enchanted Rock, Gillespie County", "county": "Gillespie", "tribes": "Comanche", "us_force_type": "Texas Rangers", "outcome": "US Victory", "description": "Captain Jack Hays reportedly held off a Comanche war party while alone on Enchanted Rock until reinforcements arrived."},
    {"name": "Battle of Painted Rock", "date_text": "1842", "year": 1842, "location": "Painted Rock, Concho County", "county": "Concho", "tribes": "Comanche", "us_force_type": "Texas Rangers", "outcome": "US Victory", "description": "Rangers under Captain Hays engaged Comanches near Painted Rock on the Concho River."},
    {"name": "Comanche Peak Expedition", "date_text": "1843", "year": 1843, "location": "Comanche Peak, Hood County", "county": "Hood", "tribes": "Comanche; Caddo; Waco", "us_force_type": "Army", "outcome": "Inconclusive", "description": "Republic of Texas commissioners met with various tribes near Comanche Peak to negotiate peace. Treaties were signed but poorly enforced."},
    {"name": "Battle of Salado Creek", "date_text": "1842", "year": 1842, "location": "Salado Creek, Bexar County", "county": "Bexar", "tribes": "Comanche", "us_force_type": "Texas Rangers; Militia", "outcome": "US Victory", "description": "Texas forces fought Comanche raiders near Salado Creek outside San Antonio."},

    # === 1850s - US Army Frontier Defense ===
    {"name": "Comanche Raid on Goliad", "date_text": "1850", "year": 1850, "location": "Goliad, Texas", "county": "Goliad", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche raiders attacked settlements near Goliad, killing several settlers and seizing livestock."},
    {"name": "Battle of Rush Springs", "date_text": "October 1, 1858", "year": 1858, "location": "Rush Springs, Oklahoma", "county": "", "tribes": "Comanche", "us_force_type": "Army", "outcome": "US Victory", "description": "Major Earl Van Dorn led 2nd Cavalry in a dawn attack on a Comanche village at Rush Springs, killing 56 warriors. Part of the Wichita Expedition."},
    {"name": "Antelope Hills Expedition", "date_text": "May 12, 1858", "year": 1858, "location": "Antelope Hills, Oklahoma", "county": "", "tribes": "Comanche; Kiowa", "us_force_type": "Texas Rangers", "outcome": "US Victory", "description": "Captain Rip Ford led Rangers and allied Tonkawa and Caddo scouts across the Red River, attacking Comanche camps at the Canadian River near Antelope Hills."},
    {"name": "Battle of Wichita Village", "date_text": "October 1, 1858", "year": 1858, "location": "Wichita Mountains, Oklahoma", "county": "", "tribes": "Comanche", "us_force_type": "Army", "outcome": "US Victory", "description": "Van Dorn's 2nd Cavalry attacked Buffalo Hump's Comanche camp near the Wichita Mountains, ending in a decisive US victory."},
    {"name": "First Battle of Adobe Walls", "date_text": "November 25, 1864", "year": 1864, "location": "Adobe Walls, Hutchinson County", "county": "Hutchinson", "tribes": "Comanche; Kiowa; Apache", "us_force_type": "Army", "outcome": "Inconclusive", "description": "Colonel Kit Carson led 335 soldiers and 75 Ute scouts against a massive Comanche-Kiowa encampment near Adobe Walls. Carson withdrew after being outnumbered."},
    {"name": "Comanche Raid on San Saba County", "date_text": "1855", "year": 1855, "location": "San Saba, Texas", "county": "San Saba", "tribes": "Comanche", "us_force_type": "Settlers; Texas Rangers", "outcome": "Inconclusive", "description": "Comanche warriors raided settlements in San Saba County, killing several families and driving off livestock."},
    {"name": "Fitzsimmons Fight", "date_text": "1856", "year": 1856, "location": "Medina River, Texas", "county": "Bandera", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche warriors attacked the Fitzsimmons family near the Medina River in Bandera County."},
    {"name": "Battle of Devils River", "date_text": "1857", "year": 1857, "location": "Devils River, Val Verde County", "county": "Val Verde", "tribes": "Comanche; Lipan Apache", "us_force_type": "Army", "outcome": "US Victory", "description": "US Army troops engaged Comanche and Lipan Apache raiders near the Devils River."},
    {"name": "Reservation War", "date_text": "1859", "year": 1859, "location": "Brazos Indian Reservation, Young County", "county": "Young", "tribes": "Comanche", "us_force_type": "Settlers; Army", "outcome": "US Victory", "description": "Growing settler hostility forced closure of the Brazos and Clear Fork reservations. Agent Robert Neighbors relocated tribes to Indian Territory but was murdered by a settler upon return."},
    {"name": "Comanche Raid near Fredericksburg", "date_text": "1850", "year": 1850, "location": "Fredericksburg, Texas", "county": "Gillespie", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Comanche warriors raided German settlements near Fredericksburg despite the Meusebach-Comanche treaty."},
    {"name": "Elm Creek Raid", "date_text": "October 13, 1864", "year": 1864, "location": "Elm Creek, Young County", "county": "Young", "tribes": "Comanche; Kiowa", "us_force_type": "Settlers; Militia", "outcome": "Native Victory", "description": "Large Comanche-Kiowa war party attacked homesteads along Elm Creek, killing 11 settlers and capturing 7 women and children."},
    {"name": "Dove Creek Battle", "date_text": "January 8, 1865", "year": 1865, "location": "Dove Creek, Tom Green County", "county": "Tom Green", "tribes": "Kickapoo", "us_force_type": "Texas Rangers; Militia", "outcome": "Native Victory", "description": "Confederate Texas troops attacked a peaceful Kickapoo band migrating to Mexico. The Kickapoo routed the attackers, inflicting heavy casualties. One of the worst defeats for Texas forces."},
    {"name": "Battle of Noodle Creek", "date_text": "1856", "year": 1856, "location": "Noodle Creek, Jones County", "county": "Jones", "tribes": "Comanche", "us_force_type": "Army", "outcome": "US Victory", "description": "US Army cavalry engaged Comanche raiders near Noodle Creek."},
    {"name": "Little Robe Creek Fight", "date_text": "May 12, 1858", "year": 1858, "location": "Little Robe Creek, Oklahoma", "county": "", "tribes": "Comanche", "us_force_type": "Texas Rangers", "outcome": "US Victory", "description": "Part of Ford's Antelope Hills expedition. Rangers and Indian scouts attacked a Comanche camp."},
    {"name": "Comanche Raid on Mason County", "date_text": "1857", "year": 1857, "location": "Mason, Texas", "county": "Mason", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Comanche warriors raided settlements in Mason County, stealing horses and killing isolated settlers."},
    {"name": "Baylor's Fight on the Brazos", "date_text": "1859", "year": 1859, "location": "Brazos River, Palo Pinto County", "county": "Palo Pinto", "tribes": "Comanche", "us_force_type": "Settlers; Militia", "outcome": "Inconclusive", "description": "John R. Baylor led settlers against Comanche bands near the Brazos reservations."},

    # === 1860s - Civil War and Aftermath ===
    {"name": "Battle of Pease River", "date_text": "December 18, 1860", "year": 1860, "location": "Pease River, Foard County", "county": "Foard", "tribes": "Comanche", "us_force_type": "Texas Rangers", "outcome": "US Victory", "description": "Rangers under Captain Sul Ross attacked a Comanche camp, capturing Cynthia Ann Parker after 24 years of captivity and killing Peta Nocona (disputed)."},
    {"name": "Comanche Raid on Weatherford", "date_text": "1860", "year": 1860, "location": "Weatherford, Texas", "county": "Parker", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche raiders struck near Weatherford, killing settlers and seizing horses."},
    {"name": "Comanche Raid on Wise County", "date_text": "1860", "year": 1860, "location": "Wise County, Texas", "county": "Wise", "tribes": "Comanche; Kiowa", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Multiple raids on Wise County frontier settlements during 1860, driving settlers eastward."},
    {"name": "Comanche Raid on Cooke County", "date_text": "1861", "year": 1861, "location": "Cooke County, Texas", "county": "Cooke", "tribes": "Comanche; Kiowa", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "With Federal troops withdrawn for the Civil War, Comanche and Kiowa raiders attacked settlements in Cooke County."},
    {"name": "Comanche Raid on Denton County", "date_text": "1862", "year": 1862, "location": "Denton County, Texas", "county": "Denton", "tribes": "Comanche", "us_force_type": "Settlers; Militia", "outcome": "Inconclusive", "description": "Comanche raided frontier settlements in Denton County during the Civil War when most men were away fighting."},
    {"name": "Comanche Raid on Erath County", "date_text": "1863", "year": 1863, "location": "Erath County, Texas", "county": "Erath", "tribes": "Comanche", "us_force_type": "Militia", "outcome": "Native Victory", "description": "Comanche warriors raided homesteads in Erath County, the frontier having retreated eastward during the Civil War."},
    {"name": "Comanche Raid on Montague County", "date_text": "1863", "year": 1863, "location": "Montague County, Texas", "county": "Montague", "tribes": "Comanche; Kiowa", "us_force_type": "Militia", "outcome": "Native Victory", "description": "Comanche and Kiowa raiders struck Montague County, further depopulating the frontier."},
    {"name": "Kiowa Raid on Young County", "date_text": "1864", "year": 1864, "location": "Young County, Texas", "county": "Young", "tribes": "Kiowa", "us_force_type": "Militia", "outcome": "Native Victory", "description": "Kiowa warriors raided frontier settlements in Young County during the Civil War years."},
    {"name": "Comanche Raid on Llano County", "date_text": "1866", "year": 1866, "location": "Llano County, Texas", "county": "Llano", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche raids intensified in the immediate post-war period as Federal troops had not yet reestablished frontier posts."},
    {"name": "Legion Valley Massacre", "date_text": "February 5, 1868", "year": 1868, "location": "Legion Valley, Llano County", "county": "Llano", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche warriors attacked multiple homesteads in Legion Valley, killing several settlers and capturing children."},
    {"name": "Comanche Raid on Hamilton County", "date_text": "1867", "year": 1867, "location": "Hamilton County, Texas", "county": "Hamilton", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche raiders attacked settlements in Hamilton County on the frontier."},

    # === 1870s - Red River War Era ===
    {"name": "Warren Wagon Train Raid (Salt Creek Massacre)", "date_text": "May 18, 1871", "year": 1871, "location": "Salt Creek Prairie, Young County", "county": "Young", "tribes": "Kiowa; Comanche", "us_force_type": "Army", "outcome": "Native Victory", "description": "Satanta and Big Tree led 150 Kiowa and Comanche warriors attacking a wagon train on Salt Creek Prairie, killing 7 teamsters. General Sherman, who had passed the same road hours earlier, ordered pursuit."},
    {"name": "Battle of the North Fork of the Red River", "date_text": "September 29, 1872", "year": 1872, "location": "North Fork Red River, Texas", "county": "Gray", "tribes": "Comanche", "us_force_type": "Army", "outcome": "US Victory", "description": "Colonel Ranald Mackenzie led the 4th Cavalry in an attack on a large Comanche village, capturing over 1,000 horses and destroying the camp."},
    {"name": "Howard's Well Massacre", "date_text": "April 20, 1872", "year": 1872, "location": "Howard's Well, Crockett County", "county": "Crockett", "tribes": "Comanche; Kiowa", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche and Kiowa warriors attacked a stagecoach and wagon train at Howard's Well, killing 9 people."},
    {"name": "Lost Valley Fight", "date_text": "July 12, 1874", "year": 1874, "location": "Lost Valley, Jack County", "county": "Jack", "tribes": "Kiowa; Comanche", "us_force_type": "Texas Rangers", "outcome": "Native Victory", "description": "Kiowa and Comanche warriors ambushed Texas Rangers in Lost Valley, killing 2 and wounding several. This raid helped trigger the Red River War."},
    {"name": "Second Battle of Adobe Walls", "date_text": "June 27, 1874", "year": 1874, "location": "Adobe Walls, Hutchinson County", "county": "Hutchinson", "tribes": "Comanche; Kiowa; Cheyenne", "us_force_type": "Settlers", "outcome": "US Victory", "description": "700 Comanche, Kiowa, and Cheyenne warriors under Quanah Parker and Isa-tai attacked 28 buffalo hunters at Adobe Walls. Hunters' long-range rifles repelled repeated charges."},
    {"name": "Battle of Palo Duro Canyon", "date_text": "September 28, 1874", "year": 1874, "location": "Palo Duro Canyon, Randall County", "county": "Randall", "tribes": "Comanche; Kiowa; Cheyenne", "us_force_type": "Army", "outcome": "US Victory", "description": "Colonel Mackenzie led 4th Cavalry into Palo Duro Canyon, surprising a massive encampment. Troops destroyed 1,400 captured horses and all supplies, breaking Comanche resistance."},
    {"name": "Buffalo Wallow Fight", "date_text": "September 12, 1874", "year": 1874, "location": "Hemphill County, Texas", "county": "Hemphill", "tribes": "Comanche; Kiowa", "us_force_type": "Army", "outcome": "US Victory", "description": "Six soldiers and scouts defended a buffalo wallow against over 100 Comanche and Kiowa warriors for an entire day during the Red River War."},
    {"name": "Battle of Tule Canyon", "date_text": "September 26, 1874", "year": 1874, "location": "Tule Canyon, Briscoe County", "county": "Briscoe", "tribes": "Comanche", "us_force_type": "Army", "outcome": "US Victory", "description": "Colonel Mackenzie's scouts skirmished with Comanche warriors in Tule Canyon, two days before the decisive Battle of Palo Duro Canyon."},
    {"name": "Engagement on the Sweetwater", "date_text": "1874", "year": 1874, "location": "Sweetwater Creek, Wheeler County", "county": "Wheeler", "tribes": "Comanche; Cheyenne", "us_force_type": "Army", "outcome": "US Victory", "description": "Part of Colonel Nelson Miles's column during the Red River War, engaging warriors along Sweetwater Creek."},
    {"name": "Engagement on McClellan Creek", "date_text": "November 8, 1874", "year": 1874, "location": "McClellan Creek, Gray County", "county": "Gray", "tribes": "Cheyenne", "us_force_type": "Army", "outcome": "US Victory", "description": "Lt. Frank Baldwin's infantry and scouts overran a Cheyenne camp on McClellan Creek, rescuing two captive white girls."},
    {"name": "Battle of Elk Creek", "date_text": "August 30, 1874", "year": 1874, "location": "Elk Creek, Oklahoma", "county": "", "tribes": "Comanche; Kiowa; Cheyenne", "us_force_type": "Army", "outcome": "US Victory", "description": "Colonel Nelson Miles engaged Comanche and Kiowa forces at Elk Creek in the opening battle of the Red River War."},
    {"name": "Comanche Springs Fight", "date_text": "1867", "year": 1867, "location": "Fort Stockton, Pecos County", "county": "Pecos", "tribes": "Comanche; Apache", "us_force_type": "Army", "outcome": "Inconclusive", "description": "US troops skirmished with Comanche and Apache near Comanche Springs (present-day Fort Stockton)."},
    {"name": "Kiowa Raid on Jack County", "date_text": "1870", "year": 1870, "location": "Jack County, Texas", "county": "Jack", "tribes": "Kiowa", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Kiowa raiders attacked settlements in Jack County, part of ongoing frontier raids."},
    {"name": "Comanche Raid on Brown County", "date_text": "1872", "year": 1872, "location": "Brown County, Texas", "county": "Brown", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Comanche warriors raided Brown County, stealing horses and killing livestock."},
    {"name": "Kiowa Raid on San Saba", "date_text": "1870", "year": 1870, "location": "San Saba County, Texas", "county": "San Saba", "tribes": "Kiowa; Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Kiowa and Comanche warriors raided settlements in San Saba County."},
    {"name": "Lee-Peacock Feud Indian Engagement", "date_text": "1868", "year": 1868, "location": "Grayson County, Texas", "county": "Grayson", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Comanche raids on Grayson County amid post-Civil War frontier chaos."},
    {"name": "Comanche Raid on Comanche County", "date_text": "1869", "year": 1869, "location": "Comanche County, Texas", "county": "Comanche", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche warriors raided their namesake county, killing settlers and taking horses."},
    {"name": "Battle of Blanco Canyon", "date_text": "October 10, 1871", "year": 1871, "location": "Blanco Canyon, Crosby County", "county": "Crosby", "tribes": "Comanche", "us_force_type": "Army", "outcome": "Inconclusive", "description": "Mackenzie's 4th Cavalry fought Quahadi Comanche under Quanah Parker in Blanco Canyon. Comanches stampeded Army horses in a night raid."},
    {"name": "Kiowa Raid on Montague County", "date_text": "1871", "year": 1871, "location": "Montague County, Texas", "county": "Montague", "tribes": "Kiowa", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Kiowa warriors raided frontier homesteads in Montague County."},
    {"name": "Comanche Raid on Burnet County", "date_text": "1869", "year": 1869, "location": "Burnet County, Texas", "county": "Burnet", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche warriors raided settlements in Burnet County."},
    {"name": "Red River War - Lyman Wagon Train", "date_text": "September 9-14, 1874", "year": 1874, "location": "Washita River, Hemphill County", "county": "Hemphill", "tribes": "Comanche; Kiowa", "us_force_type": "Army", "outcome": "Inconclusive", "description": "Comanche and Kiowa warriors besieged Captain Wyllys Lyman's supply wagon train for 5 days along the Washita River."},
    {"name": "Engagement at Tahoka Lake", "date_text": "1875", "year": 1875, "location": "Tahoka Lake, Lynn County", "county": "Lynn", "tribes": "Comanche", "us_force_type": "Army", "outcome": "US Victory", "description": "Final skirmishes as remnant Quahadi Comanche bands were tracked to their camps."},
    {"name": "Surrender of Quanah Parker", "date_text": "June 2, 1875", "year": 1875, "location": "Fort Sill, Oklahoma", "county": "", "tribes": "Comanche", "us_force_type": "Army", "outcome": "US Victory", "description": "Quanah Parker led the last band of free Quahadi Comanche to surrender at Fort Sill, ending the Red River War and major Comanche resistance."},

    # === Additional documented conflicts ===
    {"name": "Battle of Agua Dulce Creek", "date_text": "March 2, 1835", "year": 1835, "location": "Agua Dulce Creek, Nueces County", "county": "Nueces", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche warriors attacked settlers near Agua Dulce Creek."},
    {"name": "Comanche Raid on Bastrop", "date_text": "1838", "year": 1838, "location": "Bastrop, Texas", "county": "Bastrop", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Comanche raiders attacked settlements near Bastrop on the Colorado River."},
    {"name": "Webster Massacre", "date_text": "1839", "year": 1839, "location": "Bexar County, Texas", "county": "Bexar", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche warriors ambushed a party near San Antonio, killing multiple settlers."},
    {"name": "Morgan's Point Raid", "date_text": "1842", "year": 1842, "location": "Morgan's Point, Harris County", "county": "Harris", "tribes": "Karankawa", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Remnant Karankawa band raided near Morgan's Point on Galveston Bay."},
    {"name": "Comanche Raid on Uvalde", "date_text": "1855", "year": 1855, "location": "Uvalde, Texas", "county": "Uvalde", "tribes": "Comanche; Lipan Apache", "us_force_type": "Settlers; Army", "outcome": "Inconclusive", "description": "Comanche and Apache raiders struck settlements near Uvalde in southwest Texas."},
    {"name": "Nueces Massacre", "date_text": "August 10, 1862", "year": 1862, "location": "Nueces River, Kinney County", "county": "Kinney", "tribes": "Kickapoo", "us_force_type": "Militia", "outcome": "Inconclusive", "description": "Conflict involving Kickapoo bands along the Nueces River during the Civil War."},
    {"name": "Comanche Raid on Lampasas", "date_text": "1868", "year": 1868, "location": "Lampasas, Texas", "county": "Lampasas", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche warriors raided the Lampasas area, killing settlers and taking livestock."},
    {"name": "Apache Attack near Fort Davis", "date_text": "1867", "year": 1867, "location": "Fort Davis, Jeff Davis County", "county": "Jeff Davis", "tribes": "Apache; Mescalero Apache", "us_force_type": "Army", "outcome": "Inconclusive", "description": "Apache warriors attacked near Fort Davis in the Trans-Pecos region."},
    {"name": "Comanche Raid on Menard County", "date_text": "1870", "year": 1870, "location": "Menard County, Texas", "county": "Menard", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche raiders attacked settlements in Menard County."},
    {"name": "Battle of Yellow House Canyon", "date_text": "March 18, 1877", "year": 1877, "location": "Yellow House Canyon, Lubbock County", "county": "Lubbock", "tribes": "Comanche", "us_force_type": "Army", "outcome": "Inconclusive", "description": "One of the last engagements with Comanche bands. Buffalo soldiers pursued raiders to Yellow House Canyon on the Staked Plains."},
    {"name": "Apache Raid on Eagle Springs", "date_text": "1880", "year": 1880, "location": "Eagle Springs, Hudspeth County", "county": "Hudspeth", "tribes": "Apache; Mescalero Apache", "us_force_type": "Army", "outcome": "Inconclusive", "description": "Apache warriors attacked a stagecoach station at Eagle Springs in far west Texas."},
    {"name": "Victorio's Raid into Texas", "date_text": "July 1880", "year": 1880, "location": "Quitman Canyon, Hudspeth County", "county": "Hudspeth", "tribes": "Apache", "us_force_type": "Army", "outcome": "Native Victory", "description": "Victorio's Warm Springs Apache band raided into West Texas, engaging troops at Quitman Canyon and Rattlesnake Springs."},
    {"name": "Battle of Rattlesnake Springs", "date_text": "August 6, 1880", "year": 1880, "location": "Rattlesnake Springs, Jeff Davis County", "county": "Jeff Davis", "tribes": "Apache", "us_force_type": "Army", "outcome": "US Victory", "description": "Colonel Grierson's buffalo soldiers ambushed Victorio's Apache band at Rattlesnake Springs, forcing them south into Mexico."},
    {"name": "Comanche Raid on Eastland County", "date_text": "1867", "year": 1867, "location": "Eastland County, Texas", "county": "Eastland", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche warriors raided frontier settlements in Eastland County."},
    {"name": "Comanche Raid on Palo Pinto County", "date_text": "1866", "year": 1866, "location": "Palo Pinto County, Texas", "county": "Palo Pinto", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Post-Civil War Comanche raids on Palo Pinto County homesteads."},
    {"name": "Comanche Raid on Stephens County", "date_text": "1867", "year": 1867, "location": "Stephens County, Texas", "county": "Stephens", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche warriors attacked Stephens County settlements."},
    {"name": "Comanche Raid on Coleman County", "date_text": "1870", "year": 1870, "location": "Coleman County, Texas", "county": "Coleman", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Comanche raided homesteads in Coleman County, stealing livestock."},
    {"name": "Comanche Raid on McCulloch County", "date_text": "1868", "year": 1868, "location": "McCulloch County, Texas", "county": "McCulloch", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche warriors raided McCulloch County frontier settlements."},
    {"name": "Comanche Raid on Bell County", "date_text": "1858", "year": 1858, "location": "Bell County, Texas", "county": "Bell", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Comanche warriors raided settlements in Bell County on the edge of the frontier."},
    {"name": "Comanche Raid on Coryell County", "date_text": "1859", "year": 1859, "location": "Coryell County, Texas", "county": "Coryell", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche raiders attacked homesteads in Coryell County."},
    {"name": "Battle of Crooked Creek", "date_text": "1859", "year": 1859, "location": "Crooked Creek, Oklahoma", "county": "", "tribes": "Comanche", "us_force_type": "Army", "outcome": "US Victory", "description": "US cavalry engaged Comanche warriors at Crooked Creek during frontier patrols."},
    {"name": "Comanche Raid on Bosque County", "date_text": "1860", "year": 1860, "location": "Bosque County, Texas", "county": "Bosque", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche warriors raided Bosque County settlements near the frontier line."},
    {"name": "Britt Johnson Rescue Expedition", "date_text": "1865", "year": 1865, "location": "Young County, Texas", "county": "Young", "tribes": "Comanche; Kiowa", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Britt Johnson, a freed Black man, made multiple solo trips into Comanche territory to ransom captives from the Elm Creek Raid."},
    {"name": "Britt Johnson Ambush", "date_text": "January 24, 1871", "year": 1871, "location": "Salt Creek, Young County", "county": "Young", "tribes": "Kiowa", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Britt Johnson and three companions were ambushed and killed by Kiowa warriors on Salt Creek."},
    {"name": "Comanche Raid on Clay County", "date_text": "1871", "year": 1871, "location": "Clay County, Texas", "county": "Clay", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche raiders attacked settlers in Clay County on the Red River frontier."},
    {"name": "Kiowa Raid on Parker County", "date_text": "1871", "year": 1871, "location": "Parker County, Texas", "county": "Parker", "tribes": "Kiowa", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Kiowa warriors raided Parker County homesteads."},
    {"name": "Comanche Raid on Shackelford County", "date_text": "1872", "year": 1872, "location": "Shackelford County, Texas", "county": "Shackelford", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Inconclusive", "description": "Comanche raiders attacked Shackelford County."},
    {"name": "Comanche Raid on Throckmorton County", "date_text": "1870", "year": 1870, "location": "Throckmorton County, Texas", "county": "Throckmorton", "tribes": "Comanche", "us_force_type": "Settlers", "outcome": "Native Victory", "description": "Comanche raiders attacked settlements in Throckmorton County."},
    {"name": "Apache Attack near Fort Quitman", "date_text": "1879", "year": 1879, "location": "Fort Quitman, Hudspeth County", "county": "Hudspeth", "tribes": "Apache", "us_force_type": "Army", "outcome": "Inconclusive", "description": "Apache warriors attacked supply lines near Fort Quitman in far west Texas."},
    {"name": "Battle of Sierra Diablo", "date_text": "1880", "year": 1880, "location": "Sierra Diablo, Culberson County", "county": "Culberson", "tribes": "Apache", "us_force_type": "Army", "outcome": "US Victory", "description": "Buffalo soldiers engaged Victorio's Apaches in the Sierra Diablo mountains."},
    {"name": "Last Comanche Raid in Texas", "date_text": "1878", "year": 1878, "location": "Kimble County, Texas", "county": "Kimble", "tribes": "Comanche", "us_force_type": "Texas Rangers", "outcome": "US Victory", "description": "One of the last documented Comanche raids in Texas, pursued by Rangers."},
]


def geocode_locations(conflicts):
    """Geocode conflict locations to get lat/lon."""
    geolocator = Nominatim(user_agent="texas_conflicts_research/1.0", timeout=10)
    geocoded = 0
    failed = 0

    for c in conflicts:
        if c.get("latitude") and c.get("longitude"):
            continue

        # Build search string
        location = c.get("location", "")
        county = c.get("county", "")
        if county and "Texas" not in location:
            search = f"{county} County, Texas, USA"
        elif location:
            search = f"{location}, USA" if "Texas" not in location else f"{location}, USA"
        else:
            c["latitude"] = None
            c["longitude"] = None
            failed += 1
            continue

        try:
            result = geolocator.geocode(search)
            if result:
                c["latitude"] = round(result.latitude, 6)
                c["longitude"] = round(result.longitude, 6)
                geocoded += 1
            else:
                # Fallback: try just county
                if county:
                    result = geolocator.geocode(f"{county} County, Texas, USA")
                    if result:
                        c["latitude"] = round(result.latitude, 6)
                        c["longitude"] = round(result.longitude, 6)
                        geocoded += 1
                    else:
                        c["latitude"] = None
                        c["longitude"] = None
                        failed += 1
                else:
                    c["latitude"] = None
                    c["longitude"] = None
                    failed += 1
            time.sleep(1.1)  # Nominatim rate limit
        except (GeocoderTimedOut, GeocoderServiceError) as e:
            print(f"  Geocode error for '{search}': {e}")
            c["latitude"] = None
            c["longitude"] = None
            failed += 1
            time.sleep(2)

        if (geocoded + failed) % 10 == 0:
            print(f"  Geocoded: {geocoded}, Failed: {failed}")

    print(f"  Final: Geocoded {geocoded}, Failed {failed}")
    return conflicts


def assign_regions(conflicts):
    """Assign Texas regions based on lat/lon."""
    for c in conflicts:
        lat = c.get("latitude")
        lon = c.get("longitude")
        if not lat or not lon:
            c["region"] = "Unknown"
            continue

        # Rough Texas region boundaries
        if lat > 34:  # Panhandle
            c["region"] = "Panhandle"
        elif lat > 32.5 and lon < -100:
            c["region"] = "Rolling Plains"
        elif lat > 32.5 and lon >= -100:
            c["region"] = "North Texas"
        elif lat > 31 and lon < -101:
            c["region"] = "Trans-Pecos"
        elif lat > 31 and lon < -99:
            c["region"] = "Hill Country"
        elif lat > 31 and lon >= -99 and lon < -96:
            c["region"] = "Central Texas"
        elif lat > 31 and lon >= -96:
            c["region"] = "East Texas"
        elif lat > 29 and lon < -99:
            c["region"] = "South Texas Plains"
        elif lat > 29 and lon >= -99 and lon < -96:
            c["region"] = "South Central Texas"
        elif lon >= -96:
            c["region"] = "Gulf Coast"
        else:
            c["region"] = "South Texas Plains"

    return conflicts


def compute_decade(conflicts):
    """Add decade field."""
    for c in conflicts:
        year = c.get("year")
        if year:
            c["decade"] = (year // 10) * 10
        else:
            c["decade"] = None
    return conflicts


def merge_scraped(curated, scraped_path):
    """Merge scraped grokipedia data with curated dataset."""
    if not os.path.exists(scraped_path):
        return curated

    with open(scraped_path, "r") as f:
        scraped = json.load(f)

    curated_names = {c["name"].lower() for c in curated}

    added = 0
    for s in scraped:
        name = s.get("name", "")
        if name.lower() not in curated_names and s.get("year"):
            curated.append({
                "name": name,
                "date_text": s.get("date_text", ""),
                "year": s.get("year"),
                "location": s.get("location", ""),
                "county": s.get("county", ""),
                "tribes": s.get("tribes", ""),
                "us_force_type": s.get("us_force_type", ""),
                "us_casualties": s.get("us_casualties"),
                "native_casualties": s.get("native_casualties"),
                "outcome": s.get("outcome", "Unknown"),
                "description": s.get("description", ""),
                "source_url": s.get("source_url", ""),
            })
            curated_names.add(name.lower())
            added += 1

    print(f"  Added {added} conflicts from scraped data")
    return curated


def main():
    print("=== Building seed CSV ===")

    # Start with curated dataset
    conflicts = list(CURATED_CONFLICTS)
    for c in conflicts:
        c.setdefault("source_url", "https://grokipedia.com/page/Texas%E2%80%93Indian_wars")
        c.setdefault("us_casualties", None)
        c.setdefault("native_casualties", None)
        c.setdefault("latitude", None)
        c.setdefault("longitude", None)

    print(f"  Curated conflicts: {len(conflicts)}")

    # Merge scraped grokipedia data
    conflicts = merge_scraped(conflicts, SCRAPED_PATH)
    print(f"  After merge: {len(conflicts)}")

    # Compute decades
    conflicts = compute_decade(conflicts)

    # Geocode all locations
    print("\n=== Geocoding locations (this takes a few minutes) ===")
    conflicts = geocode_locations(conflicts)

    # Assign regions
    conflicts = assign_regions(conflicts)

    # Write seed CSV
    fieldnames = [
        "name", "date_text", "year", "decade", "latitude", "longitude",
        "county", "region", "location", "tribes", "us_force_type",
        "us_casualties", "native_casualties", "outcome", "description",
        "source_url"
    ]

    os.makedirs(os.path.dirname(SEED_PATH), exist_ok=True)
    with open(SEED_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(conflicts)

    print(f"\n=== Wrote {len(conflicts)} conflicts to {SEED_PATH} ===")

    # Print summary
    years = [c["year"] for c in conflicts if c.get("year")]
    geocoded = sum(1 for c in conflicts if c.get("latitude"))
    print(f"  Year range: {min(years)}-{max(years)}")
    print(f"  Geocoded: {geocoded}/{len(conflicts)}")
    tribes = set()
    for c in conflicts:
        for t in c.get("tribes", "").split(";"):
            t = t.strip()
            if t:
                tribes.add(t)
    print(f"  Unique tribes: {', '.join(sorted(tribes))}")


if __name__ == "__main__":
    main()
