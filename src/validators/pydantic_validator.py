import logging
import pandas as pd
from pydantic import ValidationError
import src.schema as schema


class PydanticValidator:
    
    def __init__(self, model_name):
        self.model_name = model_name

    def _get_schema(self, model_name):
        """Fetch the Pydantic model"""
        model = getattr(schema, model_name, None)
        
        if model is None:
            raise ValueError(f"Schema '{model_name}' not found in graph_schema.py")
            
        return model

    def validate(self, dataframe):
        """
        Validates a DataFrame against a Pydantic schema.
        Expects the DataFrame columns to match the schema's field names.
        """
        records = dataframe.to_dict(orient='records')
        validated_data = []
        
        model = self._get_schema(self.model_name)
        
        try:
            for index, record in enumerate(records):
                clean_record = {
                    k: (None if pd.api.types.is_scalar(v) and pd.isna(v) else v)
                    for k, v in record.items()
                }
                model_instance = model(**clean_record)
                validated_data.append(model_instance.model_dump())
                
        except ValidationError as e:
            logging.error(f"Validation failed for schema '{model.__name__}' at row {index}.")
            logging.error(f"Problematic Data: {clean_record}")
            raise e 
            
        return validated_data