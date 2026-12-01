# Prompts for the AI pass on Artem's photo

Used on 2026-11-14 with `generate_image_batch`, aspect ratio 16:9. Reference 1 is his original frame, reference 2 is the
designer's "100% AI" face. Seedream 5 Pro (`dola-seedream-5-0-pro-260628`, 2K) is the model he picked.

## Smiling frame, raised hand removed (concept 2, from `smiling surprised.png`)

```
Edit image 1, a real photo of a man in a black t-shirt sitting in a dim room. Image 2 is a finished thumbnail portrait of the same man and shows the look to reach.

Keep from image 1: the same man and his identity, his face shape and features, his eye colour, his hairstyle, the same smiling expression, the same head position, camera angle and framing, the same black t-shirt.

Change:
- Lighting and finish, to match image 2: bright high-key studio light from the front, luminous even skin, soft glossy highlights on the forehead, the bridge and tip of the nose, the cheekbones and the chin, bright clear eyes, clean white teeth, lighter golden-brown hair with crisp individual strands, sharp polished detail.
- Remove his raised open hand and forearm completely. Both arms are down and out of frame; his shoulders and chest show in the plain black t-shirt.
- Replace the room with a plain, evenly lit, very light grey-white studio background with nothing else in it.

Photorealistic photograph. No text, no logos, no graphics, no border.
```

## Closed-mouth frame, pointing hand added (concept 1, from `obviously.png`)

```
Edit image 1, a real photo of a man in a black t-shirt sitting in a dim room. Image 2 is a finished thumbnail portrait of the same man and shows the look to reach.

Keep from image 1: the same man and his identity, his face shape and features, his eye colour, his hairstyle, the same calm knowing expression with a closed-mouth half smile and raised brows, the same head position, camera angle and framing, the same black t-shirt.

Change:
- Lighting and finish, to match image 2: bright high-key studio light from the front, luminous even skin, soft glossy highlights on the forehead, the bridge and tip of the nose, the cheekbones and the chin, bright clear eyes, lighter golden-brown hair with crisp individual strands, sharp polished detail.
- His gesture. Remove the raised open hand on the left side of the picture; that arm is down and out of frame. Instead he points with his other hand, the one on the right side of the picture: the forearm comes up from the bottom edge of the frame in front of his chest, the hand is a relaxed fist with the index finger extended, pointing up and toward the right edge of the picture, with the fingertip at about collarbone height, to the right of his neck and inside his shoulder line. The hand and forearm are sharp, in focus, natural, with five correct fingers, lit the same way as his face.
- Replace the room with a plain, evenly lit, very light grey-white studio background with nothing else in it.

Photorealistic photograph. No text, no logos, no graphics, no border.
```

## Notes

- Describe the expression of the frame in use; the two above differ only in that line, the teeth mention and the hand paragraph.
- The models ignore "same framing" and return him smaller and centred. That is fine: the cutout is scaled in Photoshop.
- Asking to keep his eye colour does not hold; all three models moved it toward brown.
