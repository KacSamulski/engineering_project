from dataclasses import dataclass, field

@dataclass
class EstimPipeline:
    name:str=None
    denoising:callable=None
    trend:callable=None
    seasonality:callable=None



    def __call__(self, series):
        pass

    
    