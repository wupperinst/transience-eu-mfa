import logging
import yaml, os
import flodym as fd


from src.common.common_cfg import GeneralCfg
from src.buildings.buildings_model import BuildingsModel
from src.vehicles.vehicles_model import VehiclesModel
from src.plastics.plastics_model import PlasticsModel
from src.steel.steel_model import SteelModel
from src.cement_topdown.cement_topdown_model import CementTopdownModel
from src.cement_stock.cement_stock_model import CementStockModel
from src.cement_flows.cement_flows_model import CementFlowsModel

models = {
    "buildings": BuildingsModel,
    "vehicles": VehiclesModel,
    "plastics": PlasticsModel,
    "steel": SteelModel,
    "cement_topdown": CementTopdownModel,
    "cement_stock" : CementStockModel,
    "cement_flows" : CementFlowsModel
}

def get_model_config(filename):
    with open(filename, "r") as stream:
        data = yaml.safe_load(stream)
    return {k: v for k, v in data.items()}


def init_mfa(cfg: dict) -> fd.MFASystem:
    """Choose MFA subclass and return an initialized instance."""

    cfg = GeneralCfg.from_model_class(**cfg)
    mfa = models[cfg.model_class](cfg=cfg)
    return mfa


def recalculate_mfa(model_config):
    mfa = init_mfa(cfg=model_config)
    logging.info(f"{type(mfa).__name__} instance created.")
    flows_as_dataframes = mfa.run()
    
    return flows_as_dataframes



def run_eumfa(cfg_file: str):
    model_config = get_model_config(cfg_file)

    input_path = model_config.get(
        "input_data_path",
        f"data/{model_config['scenario']}_{model_config['model_class']}/input",
    )
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input data folder not found: {input_path}")
    if not os.listdir(input_path):
        raise ValueError(f"Input data folder is empty: {input_path}")
    model_config["input_data_path"] = input_path
    # The variant is passed on to the model, which then reads PARAMETER_VARIANT.csv instead of
    # PARAMETER.csv from the input datasets folder whenever such a variant-specific file exists.
    variant = model_config.get("variant") or ""
    model_config["variant"] = variant
    if "output_path" not in model_config:
        # Results go to output_VARIANT/, or to output/ if no variant is given
        output_name = f"output_{variant}" if variant else "output"
        model_config["output_path"] = (
            f"data/{model_config['scenario']}_{model_config['model_class']}/{output_name}"
        )

    try:
        logging_level = model_config['logging']['level'].upper()
    except KeyError:
        logging_level = "INFO"
    logging.basicConfig(
        format="%(asctime)s %(levelname)-8s %(message)s",
        level=logging_level,
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    flows_as_dataframes = recalculate_mfa(model_config)
    return flows_as_dataframes
