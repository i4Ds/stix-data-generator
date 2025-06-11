from params_sim import *
import time

# ================================ Generate Data =================================

def generate_data(n_sources=1):
    """
    @n_sources : Number of Gaussian sources within the image
    """
    # -------------------------- Simulate Visibilities ---------------------------

    # Simulate (random) parameters of the configuration and corresponding visibilities
    (
        xc,
        yc,
        FWHM_max,
        FWHM_min,
        flux,
        orientation,
        vis,
        _,
    ) = sm.SimulateConfig(
        n_sources, u, v, 
        sf, sr, pf, pr, 
        phase_corr, pixel_area, 
        pixel_phase_factor,
        FWHM_max_min=FWHM_max_min,
        FWHM_max_max_1=FWHM_max_max_1,
        FWHM_max_max_2=FWHM_max_max_2,
        fov=fov, ecc_min=ecc_min,
        flux_min=flux_min,
        flux_max=flux_max,
        alpha_flux=alpha_flux,
        dynamic_range = dynamic_range,
        dist_min=dist_min, 
        dist_max=dist_max,
        add_noise=add_noise)

    # ------------------------------ Compute BP Map ------------------------------
    bp_image = np.reshape(inv_F @ vis, (n_pix, n_pix))
    # -------------------------- Generate Ground Truth ---------------------------
    gt_map = np.zeros((n_pix, n_pix))
    for i in range(n_sources):
        gt_map += sm.CreateGaussianSource(
            xc[i],
            yc[i],
            FWHM_min[i],
            FWHM_max[i],
            flux[i],
            orientation[i],
            npix=n_pix,
            pix=pix_size,
        )
    # ---------------------------- Return the results ----------------------------
    return vis, bp_image, gt_map


def save_data_to_path(data_to_save, the_path):
    print("Saving data to", the_path)
    np.savez(the_path, **data_to_save)
    print("Data saved.")


# ================================================================================
# ===================================== MAIN =====================================
# ================================================================================

if __name__ == "__main__":
    # ------------------------------- Parse Arguments ------------------------------
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-p",
        "--dataset_save_path",
        type=str,
        default="out_data",
        help="The path in which the dataset will be saved.",
    )
    parser.add_argument(
        "-s",
        "--number_of_samples",
        type=int,
        default=1000,
        help="Number of samples to generate.",
    )
    parser.add_argument(
        "-t",
        "--sample_type",
        type=str,
        default="tr",
        help="Type of the sample. tr for training, test for testing, and val for validation.",
    )
    parser.add_argument(
        "-n",
        "--np_seed",
        type=int,
        default=0,
        help="Random seed for numpy.",
    )
    args = parser.parse_args()

    the_path = args.dataset_save_path
    num_samples = args.number_of_samples
    sample_type = args.sample_type
    np_seed = args.np_seed # I chose val=4, tr=33, test=13.

    # ------------------------------- Set Random Seed ------------------------------
    np.random.seed(np_seed)

    print(f"Generating a dataset of {num_samples}, pixel size {n_pix}.")

    arr_vis = []
    arr_bp = []
    arr_gt = []

    source_tracker = 0

    # ------------------------------ Generate Data -------------------------------
    print("Let's go!")
    str_source_tracker = "\n"

    start_time = time.time()

    for i in tqdm(range(num_samples)):
        if i % (num_samples // 4) == 0:
            source_tracker += 1
            str_source_tracker += f"{i} - Source tracker: {source_tracker}\n"
        vis, bp_img, gt_img = generate_data(source_tracker)
        arr_vis.append(vis)
        arr_bp.append(bp_img)
        arr_gt.append(gt_img)

    end_time = time.time()
    execution_time = end_time - start_time
    print(f"Execution time: {execution_time:.2f} seconds")

    print(str_source_tracker)

    # -------------------------------- Save Data ---------------------------------
    if not os.path.exists(the_path):
        print("Creating path", the_path)
        os.makedirs(the_path)

    arr_vis = np.array(arr_vis, dtype=np.float32)

    data_to_save = {
        "vis": arr_vis,
        "bp": np.array(arr_bp, dtype=np.float32),
    }
    bp_path = os.path.join(the_path, f"stx_{n_pix}x_{nrz.numerize(num_samples)}_vis-bp_{sample_type}.npz")
    save_data_to_path(data_to_save, bp_path)

    data_to_save = {
        "vis": arr_vis,
        "gt": np.array(arr_gt, dtype=np.float32),
    }
    gt_path = os.path.join(the_path, f"stx_{n_pix}x_{nrz.numerize(num_samples)}_vis-gt_{sample_type}.npz")
    save_data_to_path(data_to_save, gt_path)
