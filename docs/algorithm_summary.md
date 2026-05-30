# Algorithm Summary

## Image Acquisition

Two grating images are acquired through the microscope camera: the reference grating fixed on the sample stage and the moving grating attached to the transfer head. In the experimental prototype, the reference grating image is also virtually rotated to create a known crossing angle.

## Preprocessing and ROI Extraction

1. Convert the camera image to grayscale.
2. Apply histogram equalization or Gaussian smoothing when the contrast is low.
3. Segment the grating region using adaptive thresholding.
4. Use morphological closing and contour detection to identify the square grating ROI.
5. Rectify the ROI using the minimum-area rectangle orientation.

## Moire-Fringe Generation

The rectified moving-grating ROI and the rotated reference grating are superimposed. A difference image between two nearby virtual rotation states can also be used to enhance the phase-shifted Moire pattern.

## Fringe Feature Extraction

The processed Moire image is binarized and its connected components are extracted. Component centroids are grouped by lateral position, and each group is fitted with a line. The line set provides:

- slope `k`, calculated from the fitted line orientation;
- spacing `S`, calculated from the mean lateral distance between adjacent fitted fringes;
- phase `P`, calculated from the first stable fringe position relative to the calibrated zero-order reference.

## Tilt Estimation

For small angles, phase displacement is the most sensitive observable. The single-axis tilt is estimated by:

```text
theta = P / R
```

where `P` is the physical fringe displacement and `R` is the effective rotation radius. The manuscript uses `R = 100 mm`.

For two-axis operation, two orthogonal grating sets are used. Each grating set primarily measures one tilt component, and the two measured phase displacements are converted independently to roll and pitch.

## Multi-Angle Absolute Retrieval

The phase measurement is periodic with the Moire period. To remove the fringe-order ambiguity, measurements from 4 deg, 5 deg, and 7 deg crossing angles are combined. Candidate tilt values are generated for each crossing angle by adding integer multiples of the corresponding angular period. The final absolute tilt is the candidate triplet with the minimum pairwise squared difference.

