"""Handcrafted multi-layer architectural brand marks rendered in native 1024x1024 SVG."""

from __future__ import annotations

from typing import TypedDict


class BespokeMark(TypedDict):
    id: str
    subject: str
    title: str
    keywords: str
    style: str  # "duotone" | "geometric" | "organic"
    view_w: int
    view_h: int
    body: str


# Placeholders replaced dynamically by vector_renderer:
# {{GRAD_PRIMARY}} -> url(#bfGradPrimary) or flat primary hex
# {{PRIMARY}}, {{SECONDARY}}, {{ACCENT}}, {{HIGHLIGHT}}
BESPOKE_MARKS: dict[str, BespokeMark] = {
    "cat_minimal": {
        "id": "bespoke:cat_minimal",
        "subject": "cat",
        "title": "Sculptural Silhouette Cat",
        "keywords": "cat feline kitty kitten neko pet veterinary meow purr minimalist sitting tail",
        "style": "duotone",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            # Poised sitting feline silhouette with curved lotus base, alert ears & sweeping tail swoosh
            '<path fill="{{GRAD_PRIMARY}}" d="M300 842 C258 842 246 802 254 748 '
            'C268 622 308 486 368 386 C334 304 334 218 358 144 L442 232 '
            'C484 216 534 216 576 232 L660 144 C684 218 684 304 650 386 '
            'C690 458 714 544 714 646 C766 644 824 592 832 508 '
            'C838 446 798 398 766 378 C806 352 868 384 884 464 '
            'C904 568 844 710 714 748 C706 802 686 842 642 842 Z"/>'
            # Sculpted negative-space inner ears + geometric feline eyes + minimalist chest notch
            '<path fill="{{HIGHLIGHT}}" d="M384 198 L426 246 L372 280 Z"/>'
            '<path fill="{{HIGHLIGHT}}" d="M634 198 L592 246 L646 280 Z"/>'
            '<path fill="{{HIGHLIGHT}}" d="M444 330 C464 316 490 322 496 340 C478 352 454 346 444 330 Z"/>'
            '<path fill="{{HIGHLIGHT}}" d="M574 330 C554 316 528 322 522 340 C540 352 564 346 574 330 Z"/>'
            '<path fill="{{SECONDARY}}" opacity="0.28" d="M454 842 C458 682 482 558 509 494 C536 558 560 682 564 842 Z"/>'
        ),
    },
    "cat_origami": {
        "id": "bespoke:cat_origami",
        "subject": "cat",
        "title": "Faceted Origami Cat",
        "keywords": "cat feline kitty kitten origami geometric poly polygon triangle facet pet",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            # Broad-cheeked unmistakable geometric feline head (distinct rounder jaw vs pointed fox)
            '<polygon fill="{{PRIMARY}}" points="214,174 420,318 228,538"/>'
            '<polygon fill="{{SECONDARY}}" points="810,174 604,318 796,538"/>'
            '<polygon fill="{{GRAD_PRIMARY}}" points="228,538 420,318 512,348 512,776 312,718"/>'
            '<polygon fill="{{ACCENT}}" points="796,538 604,318 512,348 512,776 712,718"/>'
            '<polygon fill="{{HIGHLIGHT}}" opacity="0.38" points="420,318 512,348 604,318 512,482"/>'
            '<polygon fill="{{SECONDARY}}" points="312,718 512,776 420,828"/>'
            '<polygon fill="{{PRIMARY}}" points="712,718 512,776 604,828"/>'
            # Rounded chin plate
            '<polygon fill="{{GRAD_PRIMARY}}" points="420,828 512,776 604,828"/>'
            # Inner ear & triangular feline nose + whiskers ticks
            '<polygon fill="{{HIGHLIGHT}}" opacity="0.86" points="256,238 372,320 272,424"/>'
            '<polygon fill="{{HIGHLIGHT}}" opacity="0.86" points="768,238 652,320 752,424"/>'
            '<polygon fill="{{HIGHLIGHT}}" points="472,586 552,586 512,642"/>'
            '<polygon fill="{{HIGHLIGHT}}" points="326,486 436,518 364,548"/>'
            '<polygon fill="{{HIGHLIGHT}}" points="698,486 588,518 660,548"/>'
        ),
    },
    "fox_origami": {
        "id": "bespoke:fox_origami",
        "subject": "fox",
        "title": "Faceted Origami Fox",
        "keywords": "fox kitsune vixen sly animal origami geometric stealth sharp",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<polygon fill="{{GRAD_PRIMARY}}" points="194,162 414,332 232,538"/>'
            '<polygon fill="{{ACCENT}}" points="830,162 610,332 792,538"/>'
            '<polygon fill="{{PRIMARY}}" points="414,332 512,368 610,332 512,650"/>'
            '<polygon fill="{{HIGHLIGHT}}" opacity="0.9" points="232,538 414,332 512,650 512,854"/>'
            '<polygon fill="{{SECONDARY}}" points="792,538 610,332 512,650 512,854"/>'
            '<polygon fill="{{PRIMARY}}" opacity="0.85" points="476,784 548,784 512,854"/>'
            '<polygon fill="{{HIGHLIGHT}}" opacity="0.72" points="256,240 356,330 278,412"/>'
            '<polygon fill="{{HIGHLIGHT}}" opacity="0.72" points="768,240 668,330 746,412"/>'
        ),
    },
    "owl_crest": {
        "id": "bespoke:owl_crest",
        "subject": "owl",
        "title": "Nocturnal Crest Owl",
        "keywords": "owl wisdom bird nocturnal academic studio sharp smart watch",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<path fill="{{GRAD_PRIMARY}}" d="M238 228 L358 310 C452 276 572 276 666 310 L786 228 '
            'C792 380 778 574 686 716 C616 820 554 854 512 872 C470 854 408 820 338 716 '
            'C246 574 232 380 238 228 Z"/>'
            '<circle cx="404" cy="442" r="108" fill="{{HIGHLIGHT}}"/>'
            '<circle cx="620" cy="442" r="108" fill="{{HIGHLIGHT}}"/>'
            '<circle cx="404" cy="442" r="56" fill="{{SECONDARY}}"/>'
            '<circle cx="620" cy="442" r="56" fill="{{SECONDARY}}"/>'
            '<circle cx="418" cy="426" r="18" fill="{{HIGHLIGHT}}"/>'
            '<circle cx="634" cy="426" r="18" fill="{{HIGHLIGHT}}"/>'
            '<polygon fill="{{ACCENT}}" points="512,484 556,558 512,620 468,558"/>'
            '<path fill="{{ACCENT}}" opacity="0.88" d="M356 668 L512 798 L668 668 C610 756 560 796 512 820 C464 796 414 756 356 668 Z"/>'
        ),
    },
    "wolf_crest": {
        "id": "bespoke:wolf_crest",
        "subject": "wolf",
        "title": "Angular Apex Wolf",
        "keywords": "wolf canine hound husky timber pack predator guardian sharp",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<polygon fill="{{PRIMARY}}" points="256,144 412,334 512,296 612,334 768,144 748,452 826,568 672,720 512,868 352,720 198,568 276,452"/>'
            '<polygon fill="{{SECONDARY}}" points="512,296 612,334 748,452 672,720 512,868"/>'
            '<polygon fill="{{ACCENT}}" points="402,424 512,510 622,424 568,690 512,772 456,690"/>'
            '<polygon fill="{{HIGHLIGHT}}" points="326,464 432,506 374,536"/>'
            '<polygon fill="{{HIGHLIGHT}}" points="698,464 592,506 650,536"/>'
            '<polygon fill="{{HIGHLIGHT}}" opacity="0.9" points="476,758 548,758 512,812"/>'
        ),
    },
    "lion_geometric": {
        "id": "bespoke:lion_geometric",
        "subject": "lion",
        "title": "Regal Crest Lion",
        "keywords": "lion tiger mane leo king royal pride bold brave animal",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<polygon fill="{{ACCENT}}" points="512,130 658,202 798,194 794,354 872,492 778,658 674,804 512,882 350,804 246,658 152,492 230,354 226,194 366,202"/>'
            '<polygon fill="{{PRIMARY}}" points="512,216 694,332 686,612 512,796 338,612 330,332"/>'
            '<polygon fill="{{SECONDARY}}" points="512,216 694,332 686,612 512,796"/>'
            '<polygon fill="{{HIGHLIGHT}}" points="418,452 512,534 606,452 558,642 512,704 466,642"/>'
            '<polygon fill="{{HIGHLIGHT}}" points="366,418 446,448 394,468"/>'
            '<polygon fill="{{HIGHLIGHT}}" points="658,418 578,448 630,468"/>'
        ),
    },
    "dog_minimal": {
        "id": "bespoke:dog_minimal",
        "subject": "dog",
        "title": "Loyal Hound Profile",
        "keywords": "dog puppy pup hound canine pet vet wag bark golden retriever",
        "style": "duotone",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<path fill="{{GRAD_PRIMARY}}" d="M294 316 C294 218 392 174 512 174 C632 174 730 218 730 316 '
            'C762 356 806 436 782 528 C760 612 696 632 678 608 L652 720 C642 786 584 846 512 846 '
            'C440 846 382 786 372 720 L346 608 C328 632 264 612 242 528 C218 436 262 356 294 316 Z"/>'
            '<path fill="{{ACCENT}}" d="M274 342 C218 418 228 548 292 580 C324 554 342 462 346 362 Z"/>'
            '<path fill="{{ACCENT}}" d="M750 342 C806 418 796 548 732 580 C700 554 682 462 678 362 Z"/>'
            '<circle cx="436" cy="434" r="32" fill="{{HIGHLIGHT}}"/>'
            '<circle cx="588" cy="434" r="32" fill="{{HIGHLIGHT}}"/>'
            '<ellipse cx="512" cy="566" rx="70" ry="52" fill="{{SECONDARY}}"/>'
            '<path fill="{{HIGHLIGHT}}" opacity="0.88" d="M474 688 C496 716 528 716 550 688 C550 742 532 788 512 788 C492 788 474 742 474 688 Z"/>'
        ),
    },
    "coffee_artisan": {
        "id": "bespoke:coffee_artisan",
        "subject": "coffee",
        "title": "Artisan Crema Vessel",
        "keywords": "coffee cafe espresso latte barista cup mug tea roast bakery drink",
        "style": "duotone",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            # Steam ribbons
            '<path fill="{{ACCENT}}" d="M388 378 C354 304 438 258 398 164 C446 218 424 294 422 378 Z"/>'
            '<path fill="{{ACCENT}}" d="M512 356 C474 268 574 214 526 122 C586 184 556 266 550 356 Z"/>'
            '<path fill="{{ACCENT}}" d="M636 378 C602 304 686 258 646 164 C694 218 672 294 670 378 Z"/>'
            # Sculpted cup bowl + handle
            '<path fill="{{GRAD_PRIMARY}}" d="M226 420 H710 V548 C710 686 600 778 468 778 C336 778 226 686 226 548 Z"/>'
            '<path fill="none" stroke="{{PRIMARY}}" stroke-width="58" stroke-linecap="round" d="M694 468 C808 468 824 624 686 644"/>'
            '<rect x="184" y="806" width="568" height="62" rx="31" fill="{{SECONDARY}}"/>'
            '<ellipse cx="468" cy="422" rx="196" ry="28" fill="{{HIGHLIGHT}}" opacity="0.5"/>'
        ),
    },
    "brain_neural": {
        "id": "bespoke:brain_neural",
        "subject": "brain",
        "title": "Synaptic Neural Core",
        "keywords": "brain ai neural intelligence cognitive mind think smart llm ml science",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<path fill="{{GRAD_PRIMARY}}" d="M484 196 C382 196 300 258 286 346 C214 366 174 438 194 514 '
            'C166 576 196 664 268 690 C286 768 370 818 484 806 Z"/>'
            '<path fill="{{SECONDARY}}" d="M540 196 C642 196 724 258 738 346 C810 366 850 438 830 514 '
            'C858 576 828 664 756 690 C738 768 654 818 540 806 Z"/>'
            '<line x1="336" y1="392" x2="432" y2="486" stroke="{{HIGHLIGHT}}" stroke-width="24" stroke-linecap="round"/>'
            '<line x1="432" y1="486" x2="346" y2="612" stroke="{{HIGHLIGHT}}" stroke-width="24" stroke-linecap="round"/>'
            '<line x1="688" y1="392" x2="592" y2="486" stroke="{{ACCENT}}" stroke-width="24" stroke-linecap="round"/>'
            '<line x1="592" y1="486" x2="678" y2="612" stroke="{{ACCENT}}" stroke-width="24" stroke-linecap="round"/>'
            '<circle cx="336" cy="392" r="34" fill="{{HIGHLIGHT}}"/>'
            '<circle cx="432" cy="486" r="42" fill="{{ACCENT}}"/>'
            '<circle cx="346" cy="612" r="34" fill="{{HIGHLIGHT}}"/>'
            '<circle cx="688" cy="392" r="34" fill="{{ACCENT}}"/>'
            '<circle cx="592" cy="486" r="42" fill="{{HIGHLIGHT}}"/>'
            '<circle cx="678" cy="612" r="34" fill="{{ACCENT}}"/>'
        ),
    },
    "butterfly_prism": {
        "id": "bespoke:butterfly_prism",
        "subject": "butterfly",
        "title": "Symmetrical Prism Butterfly",
        "keywords": "butterfly moth insect flutter wing beauty transform fashion",
        "style": "duotone",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<path fill="{{GRAD_PRIMARY}}" d="M482 478 C396 226 160 156 156 346 C154 494 318 544 482 524 Z"/>'
            '<path fill="{{GRAD_PRIMARY}}" d="M542 478 C628 226 864 156 868 346 C870 494 706 544 542 524 Z"/>'
            '<path fill="{{ACCENT}}" d="M482 544 C324 548 214 660 278 784 C342 894 468 748 482 598 Z"/>'
            '<path fill="{{ACCENT}}" d="M542 544 C700 548 810 660 746 784 C682 894 556 748 542 598 Z"/>'
            '<rect x="490" y="290" width="44" height="456" rx="22" fill="{{SECONDARY}}"/>'
            '<circle cx="316" cy="368" r="44" fill="{{HIGHLIGHT}}" opacity="0.52"/>'
            '<circle cx="708" cy="368" r="44" fill="{{HIGHLIGHT}}" opacity="0.52"/>'
        ),
    },
    "rocket": {
        "id": "bespoke:rocket",
        "subject": "rocket",
        "title": "Aero Delta Rocket",
        "keywords": "rocket launch space aerospace shuttle orbit startup velocity",
        "style": "duotone",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<path fill="{{SECONDARY}}" d="M352 572 L182 752 L352 706 Z"/>'
            '<path fill="{{SECONDARY}}" d="M672 572 L842 752 L672 706 Z"/>'
            '<path fill="{{ACCENT}}" d="M428 730 L512 910 L596 730 Z"/>'
            '<path fill="{{GRAD_PRIMARY}}" d="M512 114 C640 248 672 440 650 710 H374 C352 440 384 248 512 114 Z"/>'
            '<circle cx="512" cy="410" r="88" fill="{{HIGHLIGHT}}"/>'
            '<circle cx="512" cy="410" r="54" fill="{{ACCENT}}"/>'
        ),
    },
    "bolt": {
        "id": "bespoke:bolt",
        "subject": "bolt",
        "title": "Kinetic High-Volt Bolt",
        "keywords": "bolt flash electric ev charge energy power lightning speed fast",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<polygon fill="{{GRAD_PRIMARY}}" points="580,118 242,548 492,548 416,906 782,456 522,456"/>'
            '<polygon fill="{{ACCENT}}" opacity="0.88" points="546,230 338,512 508,512 456,772 680,492 508,492"/>'
        ),
    },
    "leaf": {
        "id": "bespoke:leaf",
        "subject": "leaf",
        "title": "Dual-Blade Botanical Leaf",
        "keywords": "leaf eco green sustainability organic nature plant bio recycle bike cycle",
        "style": "duotone",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<path fill="{{GRAD_PRIMARY}}" d="M512 872 C240 732 184 422 496 154 C536 392 528 632 512 872 Z"/>'
            '<path fill="{{ACCENT}}" d="M512 872 C784 732 840 422 528 194 C500 418 504 646 512 872 Z"/>'
            '<line x1="512" y1="846" x2="512" y2="274" stroke="{{HIGHLIGHT}}" stroke-width="28" stroke-linecap="round"/>'
            '<line x1="512" y1="628" x2="380" y2="494" stroke="{{HIGHLIGHT}}" stroke-width="22" stroke-linecap="round"/>'
            '<line x1="512" y1="512" x2="646" y2="384" stroke="{{HIGHLIGHT}}" stroke-width="22" stroke-linecap="round"/>'
        ),
    },
    "shield": {
        "id": "bespoke:shield",
        "subject": "shield",
        "title": "Architectural Crest Shield",
        "keywords": "shield security fintech bank trust insurance cyber guard vault",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<path fill="{{GRAD_PRIMARY}}" d="M512 132 L836 244 V496 C836 694 676 824 512 894 C348 824 188 694 188 496 V244 Z"/>'
            '<path fill="{{SECONDARY}}" d="M512 204 L764 290 V490 C764 648 636 756 512 812 C388 756 260 648 260 490 V290 Z"/>'
            '<polyline fill="none" stroke="{{ACCENT}}" stroke-width="58" stroke-linecap="round" stroke-linejoin="round" points="374,504 474,606 664,394"/>'
        ),
    },
    "crown": {
        "id": "bespoke:crown",
        "subject": "crown",
        "title": "Royal Faceted Crown",
        "keywords": "crown royal king queen luxury fashion boutique jewelry prestige gold",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<polygon fill="{{GRAD_PRIMARY}}" points="184,712 152,324 344,508 512,216 680,508 872,324 840,712"/>'
            '<rect x="176" y="746" width="672" height="86" rx="43" fill="{{ACCENT}}"/>'
            '<circle cx="152" cy="276" r="44" fill="{{ACCENT}}"/>'
            '<circle cx="512" cy="170" r="52" fill="{{ACCENT}}"/>'
            '<circle cx="872" cy="276" r="44" fill="{{ACCENT}}"/>'
            '<polygon fill="{{HIGHLIGHT}}" opacity="0.3" points="512,216 680,508 872,324 840,712 512,712"/>'
        ),
    },
    "diamond": {
        "id": "bespoke:diamond",
        "subject": "diamond",
        "title": "Architectural Cut Diamond",
        "keywords": "diamond gem jewel crystal luxury clarity facet stone",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<polygon fill="{{ACCENT}}" points="292,212 732,212 886,428 138,428"/>'
            '<polygon fill="{{GRAD_PRIMARY}}" points="138,428 886,428 512,864"/>'
            '<polygon fill="{{SECONDARY}}" points="366,428 658,428 512,864"/>'
            '<polygon fill="{{HIGHLIGHT}}" opacity="0.45" points="366,428 512,212 658,428"/>'
        ),
    },
    "compass": {
        "id": "bespoke:compass",
        "subject": "compass",
        "title": "Precision Meridian Compass",
        "keywords": "compass navigation travel guide logistics explore direction north",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<circle cx="512" cy="512" r="348" fill="none" stroke="{{PRIMARY}}" stroke-width="52"/>'
            '<polygon fill="{{ACCENT}}" points="512,226 604,512 420,512"/>'
            '<polygon fill="{{SECONDARY}}" points="512,798 604,512 420,512"/>'
            '<circle cx="512" cy="512" r="46" fill="{{HIGHLIGHT}}" stroke="{{PRIMARY}}" stroke-width="20"/>'
        ),
    },
    "mountain": {
        "id": "bespoke:mountain",
        "subject": "mountain",
        "title": "Alpine Twin Summit",
        "keywords": "mountain peak summit outdoor adventure camp hike climb",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<circle cx="512" cy="512" r="372" fill="none" stroke="{{PRIMARY}}" stroke-width="38"/>'
            '<circle cx="678" cy="312" r="56" fill="{{ACCENT}}"/>'
            '<polygon fill="{{GRAD_PRIMARY}}" points="186,716 426,282 664,716"/>'
            '<polygon fill="{{SECONDARY}}" points="468,716 644,394 836,716"/>'
            '<polygon fill="{{HIGHLIGHT}}" points="426,282 356,412 426,380 496,412"/>'
        ),
    },
    "lotus": {
        "id": "bespoke:lotus",
        "subject": "lotus",
        "title": "Balanced Botanical Lotus",
        "keywords": "lotus yoga spa mindfulness meditation zen floral blossom flower beauty",
        "style": "duotone",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<path fill="{{ACCENT}}" d="M460 726 C268 704 166 544 196 392 C314 434 404 548 460 726 Z"/>'
            '<path fill="{{ACCENT}}" d="M564 726 C756 704 858 544 828 392 C710 434 620 548 564 726 Z"/>'
            '<path fill="{{SECONDARY}}" d="M480 732 C340 606 314 388 372 246 C444 358 476 520 480 732 Z"/>'
            '<path fill="{{SECONDARY}}" d="M544 732 C684 606 710 388 652 246 C580 358 548 520 544 732 Z"/>'
            '<path fill="{{GRAD_PRIMARY}}" d="M512 758 C394 568 412 316 512 162 C612 316 630 568 512 758 Z"/>'
        ),
    },
    "moon": {
        "id": "bespoke:moon",
        "subject": "moon",
        "title": "Crescent Nocturne Moon",
        "keywords": "moon crescent lunar night sleep dream astro star sky",
        "style": "duotone",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<path fill="{{GRAD_PRIMARY}}" d="M622 174 C402 186 244 356 266 566 C288 766 472 888 674 844 '
            'C508 820 398 678 408 504 C418 336 512 228 622 174 Z"/>'
            '<polygon fill="{{ACCENT}}" points="694,284 722,356 794,384 722,412 694,484 666,412 594,384 666,356"/>'
        ),
    },
    "flame": {
        "id": "bespoke:flame",
        "subject": "flame",
        "title": "Kinetic Sculpted Flame",
        "keywords": "flame fire ignite heat sport gym fitness passion energy hot",
        "style": "duotone",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<path fill="{{GRAD_PRIMARY}}" d="M524 128 C674 294 786 430 762 636 C744 796 634 892 512 892 '
            'C356 892 252 770 264 606 C272 486 350 390 412 326 C400 412 438 448 474 422 C464 316 490 212 524 128 Z"/>'
            '<path fill="{{ACCENT}}" d="M522 442 C606 534 656 618 632 728 C612 812 562 848 512 848 '
            'C434 848 386 780 394 696 C402 612 464 532 522 442 Z"/>'
        ),
    },
    "wave": {
        "id": "bespoke:wave",
        "subject": "wave",
        "title": "Harmonic Ocean Wave",
        "keywords": "wave water ocean sea surf flow stream aqua marine sound beverage",
        "style": "duotone",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<circle cx="512" cy="512" r="356" fill="{{SECONDARY}}"/>'
            '<path fill="none" stroke="{{GRAD_PRIMARY}}" stroke-width="64" stroke-linecap="round" d="M234 402 C346 286 446 286 512 402 C578 518 678 518 790 402"/>'
            '<path fill="none" stroke="{{ACCENT}}" stroke-width="64" stroke-linecap="round" d="M234 548 C346 432 446 432 512 548 C578 664 678 664 790 548"/>'
            '<path fill="none" stroke="{{HIGHLIGHT}}" stroke-width="52" stroke-linecap="round" d="M266 686 C364 590 454 590 512 686 C570 782 660 782 758 686"/>'
        ),
    },
    "circuit": {
        "id": "bespoke:circuit",
        "subject": "circuit",
        "title": "Hexagon Neural Circuit",
        "keywords": "circuit ai tech software chip silicon code cyber robot data",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<polygon fill="{{SECONDARY}}" stroke="{{PRIMARY}}" stroke-width="38" points="512,158 818,334 818,688 512,866 206,688 206,334"/>'
            '<line x1="512" y1="512" x2="368" y2="394" stroke="{{ACCENT}}" stroke-width="32" stroke-linecap="round"/>'
            '<line x1="512" y1="512" x2="656" y2="394" stroke="{{ACCENT}}" stroke-width="32" stroke-linecap="round"/>'
            '<line x1="512" y1="512" x2="368" y2="634" stroke="{{ACCENT}}" stroke-width="32" stroke-linecap="round"/>'
            '<line x1="512" y1="512" x2="656" y2="634" stroke="{{ACCENT}}" stroke-width="32" stroke-linecap="round"/>'
            '<circle cx="368" cy="394" r="46" fill="{{ACCENT}}" stroke="{{HIGHLIGHT}}" stroke-width="14"/>'
            '<circle cx="656" cy="394" r="46" fill="{{ACCENT}}" stroke="{{HIGHLIGHT}}" stroke-width="14"/>'
            '<circle cx="368" cy="634" r="46" fill="{{ACCENT}}" stroke="{{HIGHLIGHT}}" stroke-width="14"/>'
            '<circle cx="656" cy="634" r="46" fill="{{ACCENT}}" stroke="{{HIGHLIGHT}}" stroke-width="14"/>'
            '<circle cx="512" cy="512" r="78" fill="{{PRIMARY}}" stroke="{{HIGHLIGHT}}" stroke-width="18"/>'
        ),
    },
    "prism": {
        "id": "bespoke:prism",
        "subject": "prism",
        "title": "Triadic Spectrum Prism",
        "keywords": "prism triangle geometry design art studio light crystal",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<polygon fill="{{PRIMARY}}" points="512,158 184,798 512,566"/>'
            '<polygon fill="{{ACCENT}}" points="512,158 840,798 512,566"/>'
            '<polygon fill="{{SECONDARY}}" points="184,798 840,798 512,566"/>'
            '<polygon fill="{{HIGHLIGHT}}" opacity="0.9" points="512,418 626,646 398,646"/>'
        ),
    },
    "spark": {
        "id": "bespoke:spark",
        "subject": "spark",
        "title": "Stellar Nova Spark",
        "keywords": "spark star nova gleam innovation magic intelligence light future",
        "style": "duotone",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<path fill="{{GRAD_PRIMARY}}" d="M512 132 C540 374 650 484 892 512 C650 540 540 650 512 892 '
            'C484 650 374 540 132 512 C374 484 484 374 512 132 Z"/>'
            '<path fill="{{ACCENT}}" opacity="0.88" d="M744 202 C756 276 792 312 866 324 C792 336 756 372 744 446 C732 372 696 336 622 324 C696 312 732 276 744 202 Z"/>'
            '<circle cx="512" cy="512" r="70" fill="{{HIGHLIGHT}}"/>'
        ),
    },
    "camera": {
        "id": "bespoke:camera",
        "subject": "camera",
        "title": "Optical Shutter Lens",
        "keywords": "camera photo photography lens film cinema video creator media",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<polygon fill="{{SECONDARY}}" points="384,232 640,232 694,320 330,320"/>'
            '<rect x="168" y="314" width="688" height="474" rx="92" fill="{{GRAD_PRIMARY}}"/>'
            '<circle cx="512" cy="552" r="158" fill="{{SECONDARY}}" stroke="{{HIGHLIGHT}}" stroke-width="26"/>'
            '<circle cx="512" cy="552" r="82" fill="{{ACCENT}}"/>'
            '<circle cx="728" cy="408" r="28" fill="{{HIGHLIGHT}}"/>'
        ),
    },
    "music": {
        "id": "bespoke:music",
        "subject": "music",
        "title": "Resonant Harmonic Note",
        "keywords": "music audio sound beat podcast radio tune melody concert",
        "style": "duotone",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<path fill="{{GRAD_PRIMARY}}" d="M402 250 L754 176 V642 C754 714 694 772 618 772 '
            'C554 772 508 726 508 670 C508 614 554 570 618 570 C642 570 666 576 686 588 V318 L470 364 V710 '
            'C470 782 410 840 334 840 C270 840 224 794 224 738 C224 682 270 638 334 638 C358 638 382 644 402 656 Z"/>'
            '<rect x="402" y="294" width="352" height="48" transform="rotate(-11.8 402 294)" fill="{{ACCENT}}" opacity="0.88"/>'
        ),
    },
    "heart": {
        "id": "bespoke:heart",
        "subject": "heart",
        "title": "Embrace Sculpted Heart",
        "keywords": "heart love care charity dating kindness wellness health community",
        "style": "duotone",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<path fill="{{GRAD_PRIMARY}}" d="M512 854 C244 694 148 526 148 378 C148 250 246 168 364 168 '
            'C434 168 486 206 512 256 C538 206 590 168 660 168 C778 168 876 250 876 378 C876 526 780 694 512 854 Z"/>'
            '<path fill="{{ACCENT}}" opacity="0.72" d="M512 256 C538 206 590 168 660 168 C778 168 876 250 876 378 C876 526 780 694 512 854 Z"/>'
        ),
    },
    "cube": {
        "id": "bespoke:cube",
        "subject": "cube",
        "title": "Isometric Architectural Cube",
        "keywords": "cube block 3d crypto blockchain modular logistics software box",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<polygon fill="{{ACCENT}}" points="512,148 824,328 512,508 200,328"/>'
            '<polygon fill="{{GRAD_PRIMARY}}" points="200,328 512,508 512,872 200,692"/>'
            '<polygon fill="{{SECONDARY}}" points="824,328 512,508 512,872 824,692"/>'
            '<line x1="512" y1="508" x2="512" y2="872" stroke="{{HIGHLIGHT}}" stroke-width="18"/>'
            '<polyline fill="none" stroke="{{HIGHLIGHT}}" stroke-width="18" points="200,328 512,508 824,328"/>'
        ),
    },
    "wings": {
        "id": "bespoke:wings",
        "subject": "wings",
        "title": "Swept Aero Wings",
        "keywords": "wings bird eagle falcon phoenix fly flight swift delivery courier freedom",
        "style": "geometric",
        "view_w": 1024,
        "view_h": 1024,
        "body": (
            '<polygon fill="{{GRAD_PRIMARY}}" points="482,534 142,276 206,408 482,598"/>'
            '<polygon fill="{{ACCENT}}" points="482,610 198,448 258,568 482,670"/>'
            '<polygon fill="{{SECONDARY}}" points="482,684 268,590 326,696 482,742"/>'
            '<polygon fill="{{GRAD_PRIMARY}}" points="542,534 882,276 818,408 542,598"/>'
            '<polygon fill="{{ACCENT}}" points="542,610 826,448 766,568 542,670"/>'
            '<polygon fill="{{SECONDARY}}" points="542,684 756,590 698,696 542,742"/>'
            '<polygon fill="{{PRIMARY}}" points="512,350 562,560 512,774 462,560"/>'
        ),
    },
}


def list_bespoke_for_subject(subject: str) -> list[BespokeMark]:
    subj = subject.lower().strip()
    return [m for m in BESPOKE_MARKS.values() if m["subject"] == subj]
