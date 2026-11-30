import json
import uuid
import logging
import azure.functions as func

app = func.FunctionApp()


# Fonction 1 : HTTP Trigger -> Queue Storage
@app.route(route="HttpToQueue", methods=["POST"], auth_level=func.AuthLevel.ANONYMOUS)
@app.queue_output(arg_name="msg", queue_name="messages", connection="AzureWebJobsStorage")
def http_to_queue(req: func.HttpRequest, msg: func.Out[str]) -> func.HttpResponse:
    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse("JSON invalide", status_code=400)

    msg.set(json.dumps(body))
    logging.info("Message envoyé dans la queue : %s", body)
    return func.HttpResponse("Message envoyé dans la queue", status_code=202)


# Fonction 2 : Queue Trigger -> Table Storage
@app.queue_trigger(arg_name="item", queue_name="messages", connection="AzureWebJobsStorage")
@app.table_output(arg_name="table", table_name="Messages", connection="AzureWebJobsStorage")
def queue_to_table(item: func.QueueMessage, table: func.Out[str]):
    data = json.loads(item.get_body().decode("utf-8"))
    row = {"PartitionKey": "messages", "RowKey": str(uuid.uuid4()), **data}
    table.set(json.dumps(row))
    logging.info("Ligne écrite dans la table : %s", row)