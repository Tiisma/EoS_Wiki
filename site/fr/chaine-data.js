/* Généré par tools/chaine.py à partir des fiches métiers publiées. Ne pas modifier à la main. */
window.CHAINE = {
 "metiers": [
  {
   "id": "paysan",
   "nom": "Paysan",
   "fiche": "paysan"
  },
  {
   "id": "eleveur",
   "nom": "Éleveur",
   "fiche": "eleveur"
  },
  {
   "id": "boisier",
   "nom": "Boisier",
   "fiche": "boisier"
  },
  {
   "id": "batisseur",
   "nom": "Bâtisseur",
   "fiche": "batisseur"
  },
  {
   "id": "mineur",
   "nom": "Mineur",
   "fiche": "mineur"
  },
  {
   "id": "forgeron",
   "nom": "Forgeron",
   "fiche": "forgeron"
  },
  {
   "id": "arts-du-feu",
   "nom": "Arts du feu",
   "fiche": "arts-du-feu"
  },
  {
   "id": "drapier",
   "nom": "Drapier",
   "fiche": "drapier"
  },
  {
   "id": "tavernier",
   "nom": "Tavernier",
   "fiche": "tavernier"
  },
  {
   "id": "apothicaire",
   "nom": "Apothicaire",
   "fiche": "apothicaire"
  },
  {
   "id": "lettre",
   "nom": "Lettré",
   "fiche": "lettre-marchand"
  }
 ],
 "liens": [
  {
   "de": "apothicaire",
   "vers": "arts-du-feu",
   "objets": [
    [
     "Potasse",
     "Le verre"
    ]
   ]
  },
  {
   "de": "apothicaire",
   "vers": "boisier",
   "objets": [
    [
     "Cire",
     "Traiter les manches"
    ]
   ]
  },
  {
   "de": "apothicaire",
   "vers": "eleveur",
   "objets": [
    [
     "Remèdes en réserve",
     ""
    ]
   ]
  },
  {
   "de": "apothicaire",
   "vers": "forgeron",
   "objets": [
    [
     "Cire",
     "Traiter les manches"
    ]
   ]
  },
  {
   "de": "apothicaire",
   "vers": "lettre",
   "objets": [
    [
     "Cire d'abeille, bâtons de cire à cacheter",
     "Sceaux, cachets"
    ]
   ]
  },
  {
   "de": "apothicaire",
   "vers": "mineur",
   "objets": [
    [
     "Remèdes en réserve",
     ""
    ]
   ]
  },
  {
   "de": "apothicaire",
   "vers": "tavernier",
   "objets": [
    [
     "Miel",
     "Hydromel"
    ]
   ]
  },
  {
   "de": "arts-du-feu",
   "vers": "apothicaire",
   "objets": [
    [
     "Fioles, cruches, pots, lampe à huile",
     "Contenir, conserver, chauffer"
    ]
   ]
  },
  {
   "de": "arts-du-feu",
   "vers": "batisseur",
   "objets": [
    [
     "Briques cuites, bardeaux, tuiles, argile réfractaire, verre",
     "Murs, toits, fours, fenêtres"
    ]
   ]
  },
  {
   "de": "arts-du-feu",
   "vers": "boisier",
   "objets": [
    [
     "Pots et argile réfractaire",
     "Le goudron"
    ]
   ]
  },
  {
   "de": "arts-du-feu",
   "vers": "forgeron",
   "objets": [
    [
     "Creusets, moules, briques réfractaires",
     "Couler, bâtir les fours"
    ]
   ]
  },
  {
   "de": "arts-du-feu",
   "vers": "lettre",
   "objets": [
    [
     "Lentilles, verre, argile",
     "Instruments du ciel, sceaux"
    ]
   ]
  },
  {
   "de": "arts-du-feu",
   "vers": "mineur",
   "objets": [
    [
     "Briques réfractaires, creusets, moules",
     "Les fours et la fonte"
    ]
   ]
  },
  {
   "de": "arts-du-feu",
   "vers": "paysan",
   "objets": [
    [
     "Jarres, pots, bocaux",
     "Les réserves"
    ]
   ]
  },
  {
   "de": "arts-du-feu",
   "vers": "tavernier",
   "objets": [
    [
     "Bouteilles, verres, cruches, marmites",
     "Servir, conserver, cuisiner"
    ]
   ]
  },
  {
   "de": "batisseur",
   "vers": "apothicaire",
   "objets": [
    [
     "Chaux",
     "La lessive et le savon"
    ]
   ]
  },
  {
   "de": "batisseur",
   "vers": "arts-du-feu",
   "objets": [
    [
     "Mortier",
     "Assembler les fours"
    ]
   ]
  },
  {
   "de": "batisseur",
   "vers": "eleveur",
   "objets": [
    [
     "Chaux",
     "Tannage"
    ]
   ]
  },
  {
   "de": "batisseur",
   "vers": "forgeron",
   "objets": [
    [
     "Forge bâtie, meule à aiguiser",
     "La forge, l'affûtage"
    ]
   ]
  },
  {
   "de": "batisseur",
   "vers": "paysan",
   "objets": [
    [
     "Meules, pierres de taille",
     "Le moulin"
    ]
   ]
  },
  {
   "de": "batisseur",
   "vers": "tavernier",
   "objets": [
    [
     "Fours à pain",
     "Le pain et les tourtes"
    ]
   ]
  },
  {
   "de": "boisier",
   "vers": "apothicaire",
   "objets": [
    [
     "Seaux, planches, résine, écorce médicinale",
     "Le bouturage, les ruches, les attelles, certains remèdes"
    ]
   ]
  },
  {
   "de": "boisier",
   "vers": "arts-du-feu",
   "objets": [
    [
     "Bois de chauffage, charbon",
     "Cuire, fondre, faire la cendre"
    ],
    [
     "Planches, résine, axe",
     "L'établi, la palette, le tour"
    ]
   ]
  },
  {
   "de": "boisier",
   "vers": "batisseur",
   "objets": [
    [
     "Planches, poutres, poteaux, bâtons, échafaudages",
     "Charpentes de toit, chantiers, étais"
    ]
   ]
  },
  {
   "de": "boisier",
   "vers": "drapier",
   "objets": [
    [
     "Rouet, métier à tisser, tonneaux",
     "Filer, tisser, teindre"
    ],
    [
     "Tanin",
     "Les teintes brunes"
    ]
   ]
  },
  {
   "de": "boisier",
   "vers": "eleveur",
   "objets": [
    [
     "Planches, tonneaux, mangeoires, clôtures",
     "Enclos, tannerie"
    ],
    [
     "Écorce à tan",
     "Le tanin, seul moyen de faire du cuir"
    ]
   ]
  },
  {
   "de": "boisier",
   "vers": "forgeron",
   "objets": [
    [
     "Charbon de bois",
     "La forge, la fonte"
    ],
    [
     "Manches d'outils, axes, engrenages",
     "Monter les outils, le marteau mécanique"
    ]
   ]
  },
  {
   "de": "boisier",
   "vers": "lettre",
   "objets": [
    [
     "Tanin, charbon, planches",
     "Restauration, cartes, mobilier"
    ],
    [
     "Étals, chariots",
     "Le commerce"
    ]
   ]
  },
  {
   "de": "boisier",
   "vers": "mineur",
   "objets": [
    [
     "Poteaux, poutres, planches, engrenages",
     "Étais, installations de lavage, machines"
    ],
    [
     "Charbon de bois",
     "La fonte"
    ]
   ]
  },
  {
   "de": "boisier",
   "vers": "paysan",
   "objets": [
    [
     "Planches, engrenages, axes, roue à aubes, ailes de moulin",
     "Silos, caisses, moulin"
    ],
    [
     "Charbon",
     "Enrichir la terre"
    ]
   ]
  },
  {
   "de": "boisier",
   "vers": "tavernier",
   "objets": [
    [
     "Tonneaux, cuves, pressoirs",
     "Fermenter, fouler, presser, stocker"
    ]
   ]
  },
  {
   "de": "drapier",
   "vers": "apothicaire",
   "objets": [
    [
     "Fil et toile de lin",
     "Bandages, pansements, cadres de ruche"
    ]
   ]
  },
  {
   "de": "drapier",
   "vers": "batisseur",
   "objets": [
    [
     "Cordes, ficelles",
     "Échafaudages"
    ],
    [
     "Teintures",
     "Enduits colorés"
    ]
   ]
  },
  {
   "de": "drapier",
   "vers": "boisier",
   "objets": [
    [
     "Cordes, toile de lin",
     "Tréteaux, voiles de moulin et de bateau, bâches"
    ]
   ]
  },
  {
   "de": "drapier",
   "vers": "eleveur",
   "objets": [
    [
     "Toile de lin, ficelle, cordes",
     "Fromage, sacs"
    ],
    [
     "Selles, brides, sacoches",
     "Les montures"
    ]
   ]
  },
  {
   "de": "drapier",
   "vers": "forgeron",
   "objets": [
    [
     "Ficelle, bandes de tissu",
     "Les ligatures des outils"
    ]
   ]
  },
  {
   "de": "drapier",
   "vers": "lettre",
   "objets": [
    [
     "Teintures, toile",
     "Encre, cire de couleur, restauration"
    ]
   ]
  },
  {
   "de": "drapier",
   "vers": "mineur",
   "objets": [
    [
     "Ficelle, cordes, sacs de mineur",
     "Mèches, transport des déblais"
    ]
   ]
  },
  {
   "de": "drapier",
   "vers": "paysan",
   "objets": [
    [
     "Toile, ficelle, cordes, sacs",
     "Sacs de graines, bottes de foin"
    ]
   ]
  },
  {
   "de": "drapier",
   "vers": "tavernier",
   "objets": [
    [
     "Toile de lin",
     "La presse"
    ]
   ]
  },
  {
   "de": "eleveur",
   "vers": "apothicaire",
   "objets": [
    [
     "Os, graisse, cuir, peaux",
     "Onguents, savon, sutures, prothèses"
    ]
   ]
  },
  {
   "de": "eleveur",
   "vers": "arts-du-feu",
   "objets": [
    [
     "Graisse",
     "Le tour"
    ]
   ]
  },
  {
   "de": "eleveur",
   "vers": "boisier",
   "objets": [
    [
     "Cuir, peaux",
     "Bâches et poignées de chariot"
    ],
    [
     "Graisse",
     "Traiter les manches"
    ]
   ]
  },
  {
   "de": "eleveur",
   "vers": "drapier",
   "objets": [
    [
     "Laine, cuir, peaux, fourrures",
     "Drap, vêtements, sangles"
    ]
   ]
  },
  {
   "de": "eleveur",
   "vers": "forgeron",
   "objets": [
    [
     "Cuir, tendons",
     "Les ligatures des outils"
    ],
    [
     "Graisse",
     "Traiter les manches"
    ]
   ]
  },
  {
   "de": "eleveur",
   "vers": "lettre",
   "objets": [
    [
     "Peaux grattées, cuir, plumes",
     "Parchemin, reliures, plumes à écrire"
    ]
   ]
  },
  {
   "de": "eleveur",
   "vers": "paysan",
   "objets": [
    [
     "Fumure, os broyés, cuir",
     "Enrichir la terre, le fléau"
    ]
   ]
  },
  {
   "de": "eleveur",
   "vers": "tavernier",
   "objets": [
    [
     "Viande, fromage, lait, œufs",
     "La cuisine"
    ]
   ]
  },
  {
   "de": "forgeron",
   "vers": "apothicaire",
   "objets": [
    [
     "Plaques de cuivre et de métal, instruments de chirurgie, ciseaux, couteaux",
     "L'alambic, le chaudron, les opérations"
    ]
   ]
  },
  {
   "de": "forgeron",
   "vers": "arts-du-feu",
   "objets": [
    [
     "Canne, louche, pinces, cisailles, plaques, trappes en fer",
     "Les outils et les fours"
    ]
   ]
  },
  {
   "de": "forgeron",
   "vers": "batisseur",
   "objets": [
    [
     "Coins, ciseaux, marteaux, pelles, pied-de-biche, tiges, plaques",
     "La carrière, la taille, la maçonnerie"
    ]
   ]
  },
  {
   "de": "forgeron",
   "vers": "boisier",
   "objets": [
    [
     "Fers de hache, de merlin, d'écorçoir, lames de scie, couteaux",
     "Abattre, fendre, écorcer, scier"
    ],
    [
     "Clous, ferrures, plaques, moyeux, cerclages",
     "Machines, chariots, coffres, roues"
    ]
   ]
  },
  {
   "de": "forgeron",
   "vers": "drapier",
   "objets": [
    [
     "Aiguilles, alênes, ciseaux, règles",
     "Couper, coudre"
    ],
    [
     "Boutons, lingots d'or et d'argent",
     "Les vêtements, les fils précieux"
    ]
   ]
  },
  {
   "de": "forgeron",
   "vers": "eleveur",
   "objets": [
    [
     "Couteaux, couperet, cisailles, crochets, plaques, clous",
     "Boucherie, tonte, tables de travail"
    ]
   ]
  },
  {
   "de": "forgeron",
   "vers": "lettre",
   "objets": [
    [
     "Laiton, cuivre, cadenas",
     "Instruments, sûreté"
    ]
   ]
  },
  {
   "de": "forgeron",
   "vers": "mineur",
   "objets": [
    [
     "Pioches, pelles, forets, clous, tiges, plaques",
     "Prospecter, abattre, forer, équiper la laverie"
    ],
    [
     "Lanternes",
     "S'éclairer sous terre"
    ]
   ]
  },
  {
   "de": "forgeron",
   "vers": "paysan",
   "objets": [
    [
     "Houe, faux, couteau, cisailles, pelle, clous et ferrures",
     "Labourer, faucher, récolter, assembler"
    ]
   ]
  },
  {
   "de": "forgeron",
   "vers": "tavernier",
   "objets": [
    [
     "Robinets, chopes et gobelets de métal",
     "Tirer et servir"
    ],
    [
     "Chaudière",
     "Distiller"
    ]
   ]
  },
  {
   "de": "lettre",
   "vers": "apothicaire",
   "objets": [
    [
     "Parchemin, encre, livres vierges",
     "Étiquettes, comptes rendus, copie des traités"
    ]
   ]
  },
  {
   "de": "lettre",
   "vers": "eleveur",
   "objets": [
    [
     "Calendrier, saisons",
     ""
    ]
   ]
  },
  {
   "de": "lettre",
   "vers": "mineur",
   "objets": [
    [
     "Cartes, cartes vierges, routes balisées",
     ""
    ]
   ]
  },
  {
   "de": "lettre",
   "vers": "paysan",
   "objets": [
    [
     "Calendrier, saisons",
     ""
    ]
   ]
  },
  {
   "de": "mineur",
   "vers": "apothicaire",
   "objets": [
    [
     "Soufre",
     ""
    ]
   ]
  },
  {
   "de": "mineur",
   "vers": "arts-du-feu",
   "objets": [
    [
     "Sable, quartz, argile réfractaire, minéraux",
     "Le verre, les briques réfractaires, les couleurs"
    ]
   ]
  },
  {
   "de": "mineur",
   "vers": "batisseur",
   "objets": [
    [
     "Calcaire, craie, sable, gravier, argile",
     "Chaux, mortier, plâtre, torchis"
    ]
   ]
  },
  {
   "de": "mineur",
   "vers": "boisier",
   "objets": [
    [
     "Sable",
     "Le papier de verre"
    ]
   ]
  },
  {
   "de": "mineur",
   "vers": "eleveur",
   "objets": [
    [
     "Chaux, borax, sel",
     "Tannage, lavage de la laine, fromage"
    ]
   ]
  },
  {
   "de": "mineur",
   "vers": "forgeron",
   "objets": [
    [
     "Lingots et métal brut",
     "Tout"
    ],
    [
     "Charbon de terre",
     "La forge, la fonte"
    ]
   ]
  },
  {
   "de": "mineur",
   "vers": "tavernier",
   "objets": [
    [
     "Sel",
     "Saumure, salaison"
    ]
   ]
  },
  {
   "de": "paysan",
   "vers": "apothicaire",
   "objets": [
    [
     "Huile de lin et de tournesol",
     ""
    ],
    [
     "Fleurs",
     ""
    ]
   ]
  },
  {
   "de": "paysan",
   "vers": "batisseur",
   "objets": [
    [
     "Herbe sèche, paille, chaume",
     "Torchis, toits"
    ]
   ]
  },
  {
   "de": "paysan",
   "vers": "drapier",
   "objets": [
    [
     "Lin",
     "Ficelle, toile"
    ]
   ]
  },
  {
   "de": "paysan",
   "vers": "eleveur",
   "objets": [
    [
     "Foin, paille, grain de fourrage",
     "Nourrir les bêtes, surtout l'hiver"
    ]
   ]
  },
  {
   "de": "paysan",
   "vers": "forgeron",
   "objets": [
    [
     "Huile",
     "Traiter les manches"
    ]
   ]
  },
  {
   "de": "paysan",
   "vers": "mineur",
   "objets": [
    [
     "Nourriture",
     "Tenir sous terre"
    ]
   ]
  },
  {
   "de": "paysan",
   "vers": "tavernier",
   "objets": [
    [
     "Fruits, céréales, farine",
     "Jus, cidre, bière, pain"
    ],
    [
     "Huile",
     "La cuisine"
    ],
    [
     "Paille",
     "La presse"
    ]
   ]
  },
  {
   "de": "tavernier",
   "vers": "apothicaire",
   "objets": [
    [
     "Cidre, alcool fort, vinaigre",
     "La distillation et les teintures"
    ]
   ]
  },
  {
   "de": "tavernier",
   "vers": "arts-du-feu",
   "objets": [
    [
     "Alcool",
     "Le chalumeau"
    ]
   ]
  },
  {
   "de": "tavernier",
   "vers": "eleveur",
   "objets": [
    [
     "Sel",
     "Saler les peaux, fromage"
    ]
   ]
  },
  {
   "de": "tavernier",
   "vers": "mineur",
   "objets": [
    [
     "Nourriture",
     "Tenir sous terre"
    ]
   ]
  }
 ]
};
