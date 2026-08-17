trigger ContactRecordCollectorTrigger on Contact (after insert, after update, after undelete) {
    BulkTriggerHandler.handleContacts(Trigger.new);
}
